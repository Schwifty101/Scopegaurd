"""Unit tests for ScopeGuard guardrails, PDF extraction, and pipeline orchestration."""
from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import patch

import fitz
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pdf_extract import extract_text_from_pdf
from pipeline import (
    ClassificationResult,
    DraftOutput,
    EffortEstimate,
    redact_pii,
    restore_pii,
    run_message_check,
    verify_citation,
)


def test_pii_redaction_and_restore():
    raw = "Email ali.khan@example.com or call +92 300 123 4567; wire to PK36SCBL0000001123456702."
    redacted, mapping = redact_pii(raw)
    assert "ali.khan@example.com" not in redacted
    assert "300 123 4567" not in redacted
    assert "PK36SCBL0000001123456702" not in redacted
    assert "[EMAIL_1]" in redacted
    assert "[IBAN_1]" in redacted
    assert restore_pii(redacted, mapping) == raw


def test_verify_citation_exact_fuzzy_and_hallucination():
    clauses = [
        {"clause_ref": "C1", "category": "deliverable", "text": "Build a 5-page marketing website in Webflow."},
        {"clause_ref": "C2", "category": "exclusion", "text": "Backend APIs and user login are excluded."},
    ]
    # Exact substring match
    ok, _ = verify_citation("C2", "Backend APIs and user login are excluded.", clauses)
    assert ok is True

    # Valid abstention when no clause covers the request
    ok, _ = verify_citation(None, None, clauses)
    assert ok is True

    # Hallucinated clause ref
    ok, msg = verify_citation("C9", "Backend APIs", clauses)
    assert ok is False and "does not exist" in msg

    # Hallucinated quote against existing clause
    ok, msg = verify_citation("C1", "Includes mobile iOS app and payment gateway.", clauses)
    assert ok is False and "does not match" in msg


def test_run_message_check_downgrades_unverified_citation():
    clauses = [{"clause_ref": "C1", "category": "deliverable", "text": "Design 3 landing page mockups."}]
    fake_cls = ClassificationResult(
        verdict="out_of_scope",
        confidence=0.95,
        cited_clause_ref="C1",
        cited_quote="Completely fabricated quote not in contract",
        rationale="Extra work requested.",
    )
    fake_effort = EffortEstimate(hours_min=2.0, hours_max=4.0, suggested_price=75.0, basis="Similar task")
    fake_draft = DraftOutput(reply="Could you clarify what you need for [EMAIL_1]?", change_order=None)

    with (
        patch("pipeline.classify_request", return_value=(fake_cls, {"latency_ms": 10})),
        patch("pipeline.estimate_effort", return_value=(fake_effort, {"latency_ms": 10})),
        patch("pipeline.draft_response", return_value=(fake_draft, {"latency_ms": 10})),
    ):
        res = run_message_check(
            message_text="Send updates to client@acme.com and add a mobile app.",
            all_clauses=clauses,
            retrieved_clauses=clauses,
            similar_tasks=[],
            hourly_rate=25.0,
            use_verifier=True,
            log_to_db=False,
        )

    assert res["verified"] is False
    assert res["verdict"] == "ambiguous"
    assert res["cited_clause_ref"] is None
    assert "client@acme.com" not in res["body_redacted"]
    assert "client@acme.com" in res["draft_reply"]


def test_pdf_extraction_digital_pdf():
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), "Statement of Work: Build a 5-page website for $1200 with 2 revisions.")
    pdf_bytes = doc.tobytes()
    extracted = extract_text_from_pdf(pdf_bytes)
    assert "5-page website" in extracted
    assert "$1200" in extracted


def test_api_health():
    from main import app

    client = TestClient(app)
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"
