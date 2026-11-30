"""Seed Postgres with realistic dummy projects, indexed clauses, checked messages, and past tasks."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parent))
load_dotenv(Path(__file__).resolve().parents[1] / ".env")

from db import get_conn, get_or_create_user, init_schema
from llm import embed_texts

PROJECTS = [
    {
        "title": "Acme Studio — Webflow Marketing Site",
        "client_email": "sarah@acmestudio.io",
        "raw_contract_text": (
            "Statement of Work: Build a 5-page marketing website in Webflow (Home, About, Services, Pricing, Contact). "
            "Includes 2 rounds of design revisions and basic on-page SEO meta tags. "
            "Backend APIs, user authentication, e-commerce checkout, and copywriting are excluded. "
            "Delivery deadline: Dec 20, 2026. Fixed price: $1,200."
        ),
        "ledger": {
            "deliverables": [
                "5-page marketing website in Webflow (Home, About, Services, Pricing, Contact)",
                "Basic on-page SEO meta tags",
            ],
            "exclusions": ["Backend APIs", "User authentication", "E-commerce checkout", "Copywriting"],
            "revision_rounds": 2,
            "deadline": "Dec 20, 2026",
            "price": "$1,200",
            "clauses": [
                {"clause_ref": "C1", "category": "deliverable", "text": "Build a 5-page marketing website in Webflow (Home, About, Services, Pricing, Contact)."},
                {"clause_ref": "C2", "category": "revision", "text": "Includes 2 rounds of design revisions and basic on-page SEO meta tags."},
                {"clause_ref": "C3", "category": "exclusion", "text": "Backend APIs, user authentication, e-commerce checkout, and copywriting are excluded."},
                {"clause_ref": "C4", "category": "deadline", "text": "Delivery deadline: Dec 20, 2026."},
                {"clause_ref": "C5", "category": "price", "text": "Fixed price: $1,200."},
            ],
        },
        "messages": [
            {
                "sender": "sarah@acmestudio.io",
                "body_redacted": "Hey! Could you also add a client login portal where customers can download their monthly PDF invoices?",
                "verdict": "out_of_scope",
                "confidence": 0.96,
                "cited_clause_ref": "C3",
                "cited_quote": "Backend APIs, user authentication, e-commerce checkout, and copywriting are excluded.",
                "rationale": "A customer login portal with invoice downloads requires user authentication and backend APIs, explicitly excluded in C3.",
                "verified": True,
                "est_hours_min": 8.0,
                "est_hours_max": 12.0,
                "est_price": 250.0,
                "draft_reply": (
                    "Hi Sarah, happy to help with a client invoice portal! Since user authentication and backend APIs "
                    "are outside our current Webflow agreement (Clause C3), I've put together a quick change order below "
                    "so we can add it cleanly without delaying the Dec 20 site launch."
                ),
                "draft_change_order": (
                    "CHANGE ORDER #1 — Client Login & Invoice Portal\n"
                    "- Scope Addition: User authentication + client portal with PDF invoice downloads\n"
                    "- Estimated Effort: 8–12 hours\n"
                    "- Add-on Fee: $250\n"
                    "- Timeline Impact: +4 business days (after Dec 20 core launch)\n"
                    "- Reply 'Approved' to proceed."
                ),
                "dismissed": False,
            },
            {
                "sender": "sarah@acmestudio.io",
                "body_redacted": "Could you also polish our investor pitch deck a little before Friday?",
                "verdict": "ambiguous",
                "confidence": 0.68,
                "cited_clause_ref": "C1",
                "cited_quote": "Build a 5-page marketing website in Webflow (Home, About, Services, Pricing, Contact).",
                "rationale": "Polishing a pitch deck is outside the 5-page website deliverables, and the exact slide count/effort is unspecified.",
                "verified": True,
                "est_hours_min": 2.0,
                "est_hours_max": 4.0,
                "est_price": 75.0,
                "draft_reply": (
                    "Hi Sarah, I'd love to take a look! Just to make sure I scope it accurately—how many slides need "
                    "polishing, and are you looking for light layout cleanup or full redesign? Once you share the deck, "
                    "I can send a quick add-on quote."
                ),
                "draft_change_order": None,
                "dismissed": False,
            },
            {
                "sender": "sarah@acmestudio.io",
                "body_redacted": "Can we swap the hero image on the Home page and tighten the Pricing headline? This is our first revision round.",
                "verdict": "in_scope",
                "confidence": 0.94,
                "cited_clause_ref": "C2",
                "cited_quote": "Includes 2 rounds of design revisions and basic on-page SEO meta tags.",
                "rationale": "Homepage hero swap and headline tweak fall directly within the 2 included design revision rounds.",
                "verified": True,
                "est_hours_min": None,
                "est_hours_max": None,
                "est_price": None,
                "draft_reply": "Sounds good, Sarah! I'll swap the hero image and tighten the Pricing headline as part of revision round 1 and send an updated preview link today.",
                "draft_change_order": None,
                "dismissed": False,
            },
            {
                "sender": "sarah@acmestudio.io",
                "body_redacted": "Quick reminder to add the meta descriptions we talked about for each page.",
                "verdict": "ambiguous",
                "confidence": 0.62,
                "cited_clause_ref": "C2",
                "cited_quote": "Includes 2 rounds of design revisions and basic on-page SEO meta tags.",
                "rationale": "Flagged conservatively; actually covered by basic on-page SEO meta tags.",
                "verified": True,
                "est_hours_min": 0.5,
                "est_hours_max": 1.0,
                "est_price": 20.0,
                "draft_reply": "On it—I'll include the meta descriptions on all 5 pages.",
                "draft_change_order": None,
                "dismissed": True,
            },
        ],
    },
    {
        "title": "Kora Coffee — Brand Identity",
        "client_email": "omar@koracoffee.pk",
        "raw_contract_text": (
            "Brand Identity Brief: Deliver 1 primary logo, 2 secondary marks, color palette, and typography guide. "
            "Up to 3 revision rounds included. Print packaging dielines and social media templates are excluded. "
            "Due: Jan 15, 2027. Total fee: $600."
        ),
        "ledger": {
            "deliverables": ["1 primary logo", "2 secondary marks", "Color palette", "Typography guide"],
            "exclusions": ["Print packaging dielines", "Social media templates"],
            "revision_rounds": 3,
            "deadline": "Jan 15, 2027",
            "price": "$600",
            "clauses": [
                {"clause_ref": "C1", "category": "deliverable", "text": "Deliver 1 primary logo, 2 secondary marks, color palette, and typography guide."},
                {"clause_ref": "C2", "category": "revision", "text": "Up to 3 revision rounds included."},
                {"clause_ref": "C3", "category": "exclusion", "text": "Print packaging dielines and social media templates are excluded."},
                {"clause_ref": "C4", "category": "price", "text": "Due: Jan 15, 2027. Total fee: $600."},
            ],
        },
        "messages": [
            {
                "sender": "omar@koracoffee.pk",
                "body_redacted": "Love the logo! Can you also design 12 Instagram launch post templates and the 250g coffee bag print dieline?",
                "verdict": "out_of_scope",
                "confidence": 0.98,
                "cited_clause_ref": "C3",
                "cited_quote": "Print packaging dielines and social media templates are excluded.",
                "rationale": "Both Instagram templates and coffee bag print dielines are explicitly excluded under Clause C3.",
                "verified": True,
                "est_hours_min": 6.0,
                "est_hours_max": 9.0,
                "est_price": 190.0,
                "draft_reply": (
                    "Thrilled you love the logo, Omar! Print packaging dielines and social media templates aren't "
                    "part of the current brand identity package (Clause C3), so I drafted a quick add-on below if you'd "
                    "like me to tackle both next week."
                ),
                "draft_change_order": (
                    "CHANGE ORDER #1 — Social Templates + 250g Coffee Bag Dieline\n"
                    "- Scope Addition: 12 editable Instagram templates + print-ready 250g bag dieline\n"
                    "- Estimated Effort: 6–9 hours\n"
                    "- Add-on Fee: $190\n"
                    "- Timeline Impact: +3 business days\n"
                    "- Reply 'Approved' to add to the project."
                ),
                "dismissed": False,
            },
        ],
    },
]

PAST_TASKS = [
    ("Integrate Stripe checkout with webhooks and receipt emails", 6.0),
    ("Build user login + JWT auth and client dashboard", 10.0),
    ("Design 10 reusable Instagram carousel templates in Figma", 4.5),
    ("Create print-ready coffee bag packaging dieline", 3.5),
    ("Polish 15-slide investor pitch deck layout and charts", 3.0),
]


def seed() -> None:
    init_schema()
    user = get_or_create_user(os.getenv("DEV_USER_EMAIL", "demo@scopeguard.local"), hourly_rate=25.0)

    with get_conn() as conn:
        existing_titles = {
            r["title"]
            for r in conn.execute("SELECT title FROM projects WHERE user_id = %s", (user["id"],)).fetchall()
        }

        for p in PROJECTS:
            if p["title"] in existing_titles:
                continue
            proj = conn.execute(
                """
                INSERT INTO projects (user_id, title, client_email, raw_contract_text, ledger_json, confirmed)
                VALUES (%s, %s, %s, %s, %s::jsonb, TRUE)
                RETURNING id
                """,
                (user["id"], p["title"], p["client_email"], p["raw_contract_text"], json.dumps(p["ledger"])),
            ).fetchone()
            pid = proj["id"]

            clauses = p["ledger"]["clauses"]
            embs = embed_texts([c["text"] for c in clauses])
            for c, emb in zip(clauses, embs):
                conn.execute(
                    "INSERT INTO clauses (project_id, clause_ref, category, text, embedding) VALUES (%s, %s, %s, %s, %s)",
                    (pid, c["clause_ref"], c["category"], c["text"], emb),
                )

            for m in p["messages"]:
                conn.execute(
                    """
                    INSERT INTO messages (
                        project_id, source, sender, body_redacted, verdict, confidence,
                        cited_clause_ref, cited_quote, rationale, verified,
                        est_hours_min, est_hours_max, est_price, draft_reply, draft_change_order, dismissed
                    )
                    VALUES (%s, 'paste', %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        pid, m["sender"], m["body_redacted"], m["verdict"], m["confidence"],
                        m["cited_clause_ref"], m["cited_quote"], m["rationale"], m["verified"],
                        m["est_hours_min"], m["est_hours_max"], m["est_price"],
                        m["draft_reply"], m["draft_change_order"], m["dismissed"],
                    ),
                )

        existing_tasks = {
            r["description"]
            for r in conn.execute("SELECT description FROM past_tasks WHERE user_id = %s", (user["id"],)).fetchall()
        }
        new_tasks = [(d, h) for d, h in PAST_TASKS if d not in existing_tasks]
        if new_tasks:
            task_embs = embed_texts([d for d, _ in new_tasks])
            for (desc, hrs), emb in zip(new_tasks, task_embs):
                conn.execute(
                    "INSERT INTO past_tasks (user_id, description, actual_hours, embedding) VALUES (%s, %s, %s, %s)",
                    (user["id"], desc, hrs, emb),
                )

        log_count = conn.execute("SELECT COUNT(*) AS c FROM llm_logs").fetchone()["c"]
        if log_count == 0:
            for stage, in_t, out_t, ms, cost in [
                ("extract_scope", 420, 260, 510, 0.000453),
                ("classify_request", 580, 120, 340, 0.000437),
                ("estimate_effort", 310, 95, 290, 0.000258),
                ("draft_response", 460, 210, 420, 0.000437),
            ]:
                conn.execute(
                    "INSERT INTO llm_logs (stage, model, input_tokens, output_tokens, latency_ms, cost_usd) VALUES (%s, %s, %s, %s, %s, %s)",
                    (stage, "llama-3.3-70b-versatile", in_t, out_t, ms, cost),
                )

        conn.commit()
    print("Seed complete: 2 projects, 9 clauses, 5 checked messages, 5 past tasks, and sample LLM logs.")


if __name__ == "__main__":
    seed()
