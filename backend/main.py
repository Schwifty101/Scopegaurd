"""ScopeGuard FastAPI application."""
from __future__ import annotations

import json
import os
from contextlib import asynccontextmanager
from typing import Any

from dotenv import load_dotenv
from fastapi import BackgroundTasks, FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, Field

load_dotenv()

from db import (
    close_pool,
    get_conn,
    get_or_create_user,
    hybrid_retrieve_clauses,
    init_schema,
    retrieve_similar_tasks,
)
from gmail import build_auth_url, exchange_code_for_tokens, fetch_client_messages, is_gmail_configured
from llm import embed_texts
from pdf_extract import extract_text_from_pdf
from pipeline import (
    EffortEstimate,
    ScopeLedger,
    Tone,
    draft_response,
    extract_scope_ledger,
    run_message_check,
)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    try:
        init_schema()
    except Exception:
        # Allow app import/testing even when Postgres is not running yet.
        pass
    yield
    close_pool()


app = FastAPI(title="ScopeGuard API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("FRONTEND_URL", "http://localhost:5173"), "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _current_user() -> dict[str, Any]:
    # shortcut: single-user DEV_USER_EMAIL default; wire session cookie/JWT for multi-user hosting.
    email = os.getenv("DEV_USER_EMAIL", "demo@scopeguard.local")
    return get_or_create_user(email)


# --- Request Models ---

class MessageIn(BaseModel):
    body: str = Field(min_length=1)
    sender: str | None = None
    tone: Tone = "warm"


class RedraftIn(BaseModel):
    tone: Tone


class PastTaskIn(BaseModel):
    description: str = Field(min_length=2)
    actual_hours: float = Field(gt=0)


class UserSettingsIn(BaseModel):
    hourly_rate: float = Field(gt=0)


# --- Health & User ---

@app.get("/health")
def health() -> dict[str, Any]:
    return {"status": "ok", "gmail_configured": is_gmail_configured()}


@app.get("/me")
def get_me() -> dict[str, Any]:
    u = _current_user()
    return {
        "id": u["id"],
        "email": u["email"],
        "hourly_rate": float(u["hourly_rate"]),
        "gmail_connected": bool(u.get("gmail_refresh_token")),
    }


@app.patch("/me")
def update_me(payload: UserSettingsIn) -> dict[str, Any]:
    u = _current_user()
    with get_conn() as conn:
        conn.execute("UPDATE users SET hourly_rate = %s WHERE id = %s", (payload.hourly_rate, u["id"]))
        conn.commit()
    return {"id": u["id"], "email": u["email"], "hourly_rate": payload.hourly_rate}


# --- Gmail OAuth ---

@app.get("/auth/google")
def auth_google():
    if not is_gmail_configured():
        raise HTTPException(status_code=400, detail="GOOGLE_CLIENT_ID/SECRET not configured")
    return {"auth_url": build_auth_url()}


@app.get("/auth/google/callback")
def auth_google_callback(code: str):
    tokens = exchange_code_for_tokens(code)
    refresh_token = tokens.get("refresh_token")
    if not refresh_token:
        raise HTTPException(status_code=400, detail="No refresh_token returned; revoke access and retry.")
    u = _current_user()
    with get_conn() as conn:
        conn.execute("UPDATE users SET gmail_refresh_token = %s WHERE id = %s", (refresh_token, u["id"]))
        conn.commit()
    return RedirectResponse(url=f"{os.getenv('FRONTEND_URL', 'http://localhost:5173')}?gmail=connected")


# --- Projects & Scope Ledger (Stage 1) ---

@app.get("/projects")
def list_projects() -> list[dict[str, Any]]:
    u = _current_user()
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, title, client_email, ledger_json, confirmed, created_at FROM projects WHERE user_id = %s ORDER BY created_at DESC",
            (u["id"],),
        ).fetchall()
    return [dict(r) for r in rows]


@app.post("/projects")
async def create_project(
    title: str = Form(...),
    client_email: str | None = Form(None),
    contract_text: str | None = Form(None),
    file: UploadFile | None = File(None),
) -> dict[str, Any]:
    raw_text = (contract_text or "").strip()
    if file is not None:
        raw_bytes = await file.read()
        if file.filename and file.filename.lower().endswith(".pdf"):
            raw_text = extract_text_from_pdf(raw_bytes)
        else:
            raw_text = raw_bytes.decode("utf-8", errors="replace").strip()

    if not raw_text:
        raise HTTPException(status_code=400, detail="Provide either contract_text or a non-empty file.")

    u = _current_user()
    ledger, _ = extract_scope_ledger(raw_text)

    with get_conn() as conn:
        row = conn.execute(
            """
            INSERT INTO projects (user_id, title, client_email, raw_contract_text, ledger_json, confirmed)
            VALUES (%s, %s, %s, %s, %s::jsonb, FALSE)
            RETURNING id, title, client_email, ledger_json, confirmed, created_at
            """,
            (u["id"], title.strip(), client_email, raw_text, ledger.model_dump_json()),
        ).fetchone()
        conn.commit()
    return dict(row)


@app.patch("/projects/{project_id}/ledger")
def confirm_ledger(project_id: int, ledger: ScopeLedger) -> dict[str, Any]:
    """Save freelancer-edited ledger, mark confirmed, and index clauses into pgvector."""
    u = _current_user()
    clause_texts = [c.text for c in ledger.clauses]
    embeddings = embed_texts(clause_texts) if clause_texts else []

    with get_conn() as conn:
        proj = conn.execute(
            "SELECT id FROM projects WHERE id = %s AND user_id = %s", (project_id, u["id"])
        ).fetchone()
        if not proj:
            raise HTTPException(status_code=404, detail="Project not found")

        conn.execute(
            "UPDATE projects SET ledger_json = %s::jsonb, confirmed = TRUE WHERE id = %s",
            (ledger.model_dump_json(), project_id),
        )
        conn.execute("DELETE FROM clauses WHERE project_id = %s", (project_id,))
        for clause, emb in zip(ledger.clauses, embeddings):
            conn.execute(
                """
                INSERT INTO clauses (project_id, clause_ref, category, text, embedding)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (project_id, clause.clause_ref, clause.category, clause.text, emb),
            )
        conn.commit()
    return {"id": project_id, "confirmed": True, "indexed_clauses": len(ledger.clauses)}


@app.delete("/projects/{project_id}")
def delete_project(project_id: int) -> dict[str, Any]:
    u = _current_user()
    with get_conn() as conn:
        res = conn.execute("DELETE FROM projects WHERE id = %s AND user_id = %s RETURNING id", (project_id, u["id"])).fetchone()
        conn.commit()
    if not res:
        raise HTTPException(status_code=404, detail="Project not found")
    return {"deleted": project_id}


# --- Messages & Scope Checking (Stages 2–6) ---

def _process_and_store_message(
    project_id: int,
    user: dict[str, Any],
    body: str,
    sender: str | None,
    source: str,
    external_id: str | None,
    tone: Tone = "warm",
) -> dict[str, Any]:
    with get_conn() as conn:
        all_clauses = [
            dict(r)
            for r in conn.execute(
                "SELECT id, clause_ref, category, text FROM clauses WHERE project_id = %s", (project_id,)
            ).fetchall()
        ]
        recent = [
            dict(r)
            for r in conn.execute(
                "SELECT sender, body_redacted FROM messages WHERE project_id = %s ORDER BY created_at DESC LIMIT 3",
                (project_id,),
            ).fetchall()
        ]

    if not all_clauses:
        raise HTTPException(status_code=400, detail="Confirm the project's scope ledger before checking messages.")

    query_emb = embed_texts([body])[0]
    retrieved = hybrid_retrieve_clauses(project_id, body, query_emb, limit=5)
    similar_tasks = retrieve_similar_tasks(user["id"], query_emb, limit=3)

    result = run_message_check(
        message_text=body,
        all_clauses=all_clauses,
        retrieved_clauses=retrieved,
        similar_tasks=similar_tasks,
        hourly_rate=float(user["hourly_rate"]),
        recent_messages=recent,
        tone=tone,
    )

    with get_conn() as conn:
        row = conn.execute(
            """
            INSERT INTO messages (
                project_id, source, external_id, sender, body_redacted,
                verdict, confidence, cited_clause_ref, cited_quote, rationale, verified,
                est_hours_min, est_hours_max, est_price, draft_reply, draft_change_order, tone
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (project_id, external_id) WHERE external_id IS NOT NULL DO NOTHING
            RETURNING *
            """,
            (
                project_id,
                source,
                external_id,
                sender,
                result["body_redacted"],
                result["verdict"],
                result["confidence"],
                result["cited_clause_ref"],
                result["cited_quote"],
                result["rationale"],
                result["verified"],
                result["est_hours_min"],
                result["est_hours_max"],
                result["est_price"],
                result["draft_reply"],
                result["draft_change_order"],
                tone,
            ),
        ).fetchone()
        conn.commit()
    return dict(row) if row else result


@app.get("/projects/{project_id}/messages")
def list_messages(project_id: int) -> list[dict[str, Any]]:
    u = _current_user()
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT m.* FROM messages m
            JOIN projects p ON p.id = m.project_id
            WHERE m.project_id = %s AND p.user_id = %s
            ORDER BY m.created_at DESC
            """,
            (project_id, u["id"]),
        ).fetchall()
    return [dict(r) for r in rows]


@app.post("/projects/{project_id}/messages")
def check_pasted_message(project_id: int, payload: MessageIn) -> dict[str, Any]:
    u = _current_user()
    return _process_and_store_message(
        project_id=project_id,
        user=u,
        body=payload.body,
        sender=payload.sender,
        source="paste",
        external_id=None,
        tone=payload.tone,
    )


@app.post("/projects/{project_id}/messages/{msg_id}/redraft")
def redraft_message(project_id: int, msg_id: int, payload: RedraftIn) -> dict[str, Any]:
    u = _current_user()
    with get_conn() as conn:
        msg = conn.execute(
            """
            SELECT m.* FROM messages m
            JOIN projects p ON p.id = m.project_id
            WHERE m.id = %s AND m.project_id = %s AND p.user_id = %s
            """,
            (msg_id, project_id, u["id"]),
        ).fetchone()
    if not msg:
        raise HTTPException(status_code=404, detail="Message not found")

    effort = None
    if msg["est_hours_min"] is not None:
        effort = EffortEstimate(
            hours_min=float(msg["est_hours_min"]),
            hours_max=float(msg["est_hours_max"] or msg["est_hours_min"]),
            suggested_price=float(msg["est_price"] or 0),
            basis="Previously estimated",
        )
    draft, _ = draft_response(
        message_redacted=msg["body_redacted"],
        verdict=msg["verdict"],
        cited_clause_ref=msg["cited_clause_ref"],
        cited_quote=msg["cited_quote"],
        rationale=msg["rationale"] or "",
        effort=effort,
        tone=payload.tone,
    )
    with get_conn() as conn:
        updated = conn.execute(
            "UPDATE messages SET draft_reply = %s, draft_change_order = %s, tone = %s WHERE id = %s RETURNING *",
            (draft.reply, draft.change_order, payload.tone, msg_id),
        ).fetchone()
        conn.commit()
    return dict(updated)


@app.patch("/projects/{project_id}/messages/{msg_id}/dismiss")
def dismiss_message(project_id: int, msg_id: int) -> dict[str, Any]:
    u = _current_user()
    with get_conn() as conn:
        row = conn.execute(
            """
            UPDATE messages m SET dismissed = NOT dismissed
            FROM projects p
            WHERE m.id = %s AND m.project_id = %s AND p.id = m.project_id AND p.user_id = %s
            RETURNING m.id, m.dismissed
            """,
            (msg_id, project_id, u["id"]),
        ).fetchone()
        conn.commit()
    if not row:
        raise HTTPException(status_code=404, detail="Message not found")
    return dict(row)


def _sync_gmail_job(project_id: int, user: dict[str, Any], client_email: str) -> None:
    emails = fetch_client_messages(user["gmail_refresh_token"], client_email)
    with get_conn() as conn:
        existing = {
            r["external_id"]
            for r in conn.execute(
                "SELECT external_id FROM messages WHERE project_id = %s AND external_id IS NOT NULL",
                (project_id,),
            ).fetchall()
        }
    for em in emails:
        if em["external_id"] not in existing:
            _process_and_store_message(
                project_id=project_id,
                user=user,
                body=em["body"],
                sender=em["sender"],
                source="gmail",
                external_id=em["external_id"],
            )


@app.post("/projects/{project_id}/sync-gmail")
def sync_gmail(project_id: int, bg: BackgroundTasks) -> dict[str, Any]:
    # shortcut: FastAPI BackgroundTasks drops in-flight syncs on restart; upgrade to ARQ+Redis for multi-worker prod.
    u = _current_user()
    if not u.get("gmail_refresh_token"):
        raise HTTPException(status_code=400, detail="Gmail not connected. Authorize via /auth/google first.")
    with get_conn() as conn:
        proj = conn.execute(
            "SELECT client_email, confirmed FROM projects WHERE id = %s AND user_id = %s",
            (project_id, u["id"]),
        ).fetchone()
    if not proj or not proj["client_email"]:
        raise HTTPException(status_code=400, detail="Project must have a client_email set to sync Gmail.")
    if not proj["confirmed"]:
        raise HTTPException(status_code=400, detail="Confirm the scope ledger before syncing Gmail.")

    bg.add_task(_sync_gmail_job, project_id, u, proj["client_email"])
    return {"status": "sync_started", "client_email": proj["client_email"]}


# --- Past Tasks (Stage 4 learning) ---

@app.get("/past-tasks")
def list_past_tasks() -> list[dict[str, Any]]:
    u = _current_user()
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, description, actual_hours, created_at FROM past_tasks WHERE user_id = %s ORDER BY created_at DESC",
            (u["id"],),
        ).fetchall()
    return [dict(r) for r in rows]


@app.post("/past-tasks")
def add_past_task(payload: PastTaskIn) -> dict[str, Any]:
    u = _current_user()
    emb = embed_texts([payload.description])[0]
    with get_conn() as conn:
        row = conn.execute(
            """
            INSERT INTO past_tasks (user_id, description, actual_hours, embedding)
            VALUES (%s, %s, %s, %s)
            RETURNING id, description, actual_hours, created_at
            """,
            (u["id"], payload.description.strip(), payload.actual_hours, emb),
        ).fetchone()
        conn.commit()
    return dict(row)


# --- Analytics Dashboard ---

@app.get("/analytics")
def analytics() -> dict[str, Any]:
    u = _current_user()
    with get_conn() as conn:
        stats = conn.execute(
            """
            SELECT
                COUNT(*) AS total_checked,
                COUNT(*) FILTER (WHERE verdict = 'out_of_scope' AND NOT dismissed) AS out_of_scope_count,
                COUNT(*) FILTER (WHERE verdict = 'ambiguous' AND NOT dismissed) AS ambiguous_count,
                COUNT(*) FILTER (WHERE verdict = 'in_scope') AS in_scope_count,
                COUNT(*) FILTER (WHERE dismissed) AS dismissed_count,
                COALESCE(SUM((est_hours_min + est_hours_max) / 2.0) FILTER (WHERE verdict = 'out_of_scope' AND NOT dismissed), 0) AS hours_caught,
                COALESCE(SUM(est_price) FILTER (WHERE verdict = 'out_of_scope' AND NOT dismissed), 0) AS revenue_recovered
            FROM messages m
            JOIN projects p ON p.id = m.project_id
            WHERE p.user_id = %s
            """,
            (u["id"],),
        ).fetchone()
        llm_cost = conn.execute(
            "SELECT COALESCE(SUM(cost_usd), 0) AS total_cost_usd, COALESCE(AVG(latency_ms), 0) AS avg_latency_ms FROM llm_logs"
        ).fetchone()
    return {
        "total_checked": int(stats["total_checked"]),
        "out_of_scope_count": int(stats["out_of_scope_count"]),
        "ambiguous_count": int(stats["ambiguous_count"]),
        "in_scope_count": int(stats["in_scope_count"]),
        "dismissed_count": int(stats["dismissed_count"]),
        "hours_caught": round(float(stats["hours_caught"]), 1),
        "revenue_recovered": round(float(stats["revenue_recovered"]), 2),
        "llm_total_cost_usd": round(float(llm_cost["total_cost_usd"]), 4),
        "avg_latency_ms": int(llm_cost["avg_latency_ms"]),
    }
