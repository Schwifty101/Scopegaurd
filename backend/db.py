"""Postgres + pgvector connection pool and retrieval queries."""
from __future__ import annotations

import os
from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from pgvector.psycopg import register_vector
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

_pool: ConnectionPool | None = None


def _configure_conn(conn) -> None:
    register_vector(conn)


def get_pool() -> ConnectionPool:
    global _pool
    if _pool is None:
        dsn = os.getenv("DATABASE_URL", "postgresql://scopeguard:scopeguard@localhost:5433/scopeguard")
        _pool = ConnectionPool(
            dsn,
            min_size=1,
            max_size=10,
            kwargs={"row_factory": dict_row},
            configure=_configure_conn,
            open=True,
        )
    return _pool


def close_pool() -> None:
    global _pool
    if _pool is not None:
        _pool.close()
        _pool = None


@contextmanager
def get_conn() -> Generator[Any, None, None]:
    with get_pool().connection() as conn:
        yield conn


def init_schema() -> None:
    """Apply schema.sql idempotently on startup."""
    # shortcut: single schema.sql without migrations; add Alembic once deployed to persistent production DB.
    sql = (Path(__file__).parent / "schema.sql").read_text(encoding="utf-8")
    with get_conn() as conn:
        conn.execute(sql)
        conn.commit()


def get_or_create_user(email: str, hourly_rate: float = 25.0) -> dict[str, Any]:
    with get_conn() as conn:
        row = conn.execute(
            """
            INSERT INTO users (email, hourly_rate)
            VALUES (%s, %s)
            ON CONFLICT (email) DO UPDATE SET email = EXCLUDED.email
            RETURNING id, email, hourly_rate, gmail_refresh_token
            """,
            (email, hourly_rate),
        ).fetchone()
        conn.commit()
        return dict(row)


def log_llm_call(
    stage: str,
    model: str,
    input_tokens: int,
    output_tokens: int,
    latency_ms: int,
    cost_usd: float,
) -> None:
    try:
        with get_conn() as conn:
            conn.execute(
                """
                INSERT INTO llm_logs (stage, model, input_tokens, output_tokens, latency_ms, cost_usd)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (stage, model, input_tokens, output_tokens, latency_ms, cost_usd),
            )
            conn.commit()
    except Exception:
        # Never fail user requests because telemetry logging failed.
        pass


def hybrid_retrieve_clauses(
    project_id: int,
    query_text: str,
    query_embedding: list[float],
    limit: int = 5,
    rrf_k: int = 60,
) -> list[dict[str, Any]]:
    """Hybrid dense (pgvector cosine) + keyword (tsvector) search fused with RRF."""
    sql = """
    WITH dense AS (
        SELECT id, ROW_NUMBER() OVER (ORDER BY embedding <=> %s::vector) AS r
        FROM clauses
        WHERE project_id = %s AND embedding IS NOT NULL
        LIMIT 20
    ),
    sparse AS (
        SELECT id, ROW_NUMBER() OVER (ORDER BY ts_rank(tsv, websearch_to_tsquery('english', %s)) DESC) AS r
        FROM clauses
        WHERE project_id = %s AND tsv @@ websearch_to_tsquery('english', %s)
        LIMIT 20
    ),
    fused AS (
        SELECT
            COALESCE(d.id, s.id) AS id,
            COALESCE(1.0 / (%s + d.r), 0.0) + COALESCE(1.0 / (%s + s.r), 0.0) AS score
        FROM dense d
        FULL OUTER JOIN sparse s ON d.id = s.id
    )
    SELECT c.id, c.clause_ref, c.category, c.text, f.score
    FROM fused f
    JOIN clauses c ON c.id = f.id
    ORDER BY f.score DESC
    LIMIT %s
    """
    with get_conn() as conn:
        rows = conn.execute(
            sql,
            (query_embedding, project_id, query_text, project_id, query_text, rrf_k, rrf_k, limit),
        ).fetchall()
        return [dict(r) for r in rows]


def retrieve_similar_tasks(
    user_id: int,
    query_embedding: list[float],
    limit: int = 3,
) -> list[dict[str, Any]]:
    sql = """
    SELECT id, description, actual_hours, 1 - (embedding <=> %s::vector) AS similarity
    FROM past_tasks
    WHERE user_id = %s AND embedding IS NOT NULL
    ORDER BY embedding <=> %s::vector
    LIMIT %s
    """
    with get_conn() as conn:
        rows = conn.execute(sql, (query_embedding, user_id, query_embedding, limit)).fetchall()
        return [dict(r) for r in rows]
