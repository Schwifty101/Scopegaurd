"""ScopeGuard 6-stage GenAI pipeline: extraction, retrieval, classification, effort, drafting, guardrails."""
from __future__ import annotations

import os
import re
from difflib import SequenceMatcher
from typing import Any, Literal

from pydantic import BaseModel, Field

from llm import call_json_llm

Verdict = Literal["in_scope", "ambiguous", "out_of_scope"]
Tone = Literal["warm", "neutral", "firm"]


# --- Schemas ---

class ClauseItem(BaseModel):
    clause_ref: str = Field(description="Short ID like C1, C2, C3")
    category: Literal["deliverable", "exclusion", "revision", "deadline", "price", "other"]
    text: str = Field(description="Verbatim clause text copied from the contract")


class ScopeLedger(BaseModel):
    deliverables: list[str] = Field(default_factory=list)
    exclusions: list[str] = Field(default_factory=list)
    revision_rounds: int | None = None
    deadline: str | None = None
    price: str | None = None
    clauses: list[ClauseItem] = Field(default_factory=list)


class ClassificationResult(BaseModel):
    verdict: Verdict
    confidence: float = Field(ge=0.0, le=1.0)
    cited_clause_ref: str | None = Field(
        default=None,
        description="Clause ref from the provided clauses, or null if no clause covers the request",
    )
    cited_quote: str | None = Field(
        default=None,
        description="Exact verbatim substring from the cited clause, or null if no clause matches",
    )
    rationale: str = Field(description="One or two sentences explaining the verdict")


class EffortEstimate(BaseModel):
    hours_min: float = Field(ge=0.0)
    hours_max: float = Field(ge=0.0)
    suggested_price: float = Field(ge=0.0)
    basis: str = Field(description="Short explanation referencing past tasks or task complexity")


class DraftOutput(BaseModel):
    reply: str = Field(description="Polite client reply ready for freelancer review")
    change_order: str | None = Field(
        default=None,
        description="Structured change order text (scope delta, hours, price, deadline) if out_of_scope, else null",
    )


# --- Stage 6a: Reversible PII Redaction ---

# shortcut: regex PII redaction misses arbitrary person/company names; upgrade to Presidio NER if pilot leaks names.
_PII_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("EMAIL", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("PHONE", re.compile(r"(?<!\w)(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{3}\)?[\s.-]?)\d{3}[\s.-]?\d{4}(?!\w)")),
    ("IBAN", re.compile(r"\b[A-Z]{2}\d{2}[A-Z0-9]{11,30}\b")),
    ("CARD", re.compile(r"\b(?:\d[ -]*?){13,16}\b")),
]


def redact_pii(text: str) -> tuple[str, dict[str, str]]:
    """Replace emails, phone numbers, IBANs, and card numbers with reversible tokens."""
    mapping: dict[str, str] = {}
    redacted = text
    for label, pattern in _PII_PATTERNS:
        counter = 0

        def _repl(match: re.Match[str]) -> str:
            nonlocal counter
            val = match.group(0)
            for existing_token, existing_val in mapping.items():
                if existing_val == val:
                    return existing_token
            counter += 1
            token = f"[{label}_{counter}]"
            mapping[token] = val
            return token

        redacted = pattern.sub(_repl, redacted)
    return redacted, mapping


def restore_pii(text: str | None, mapping: dict[str, str]) -> str | None:
    if not text or not mapping:
        return text
    restored = text
    for token, original in mapping.items():
        restored = restored.replace(token, original)
    return restored


# --- Stage 6b: Deterministic Clause Verifier ---

def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().lower()


def verify_citation(
    cited_clause_ref: str | None,
    cited_quote: str | None,
    clauses: list[dict[str, Any]],
) -> tuple[bool, str]:
    """Verify that the cited clause exists and the quote matches its text."""
    if not cited_clause_ref:
        # Valid abstention when no clause covers the request (e.g. brand-new out-of-scope feature).
        return (cited_quote is None), "No clause covers this request."

    clause_map = {c["clause_ref"].strip().upper(): c["text"] for c in clauses}
    ref_key = cited_clause_ref.strip().upper()
    if ref_key not in clause_map:
        return False, f"Cited clause '{cited_clause_ref}' does not exist in the confirmed ledger."

    if not cited_quote or not cited_quote.strip():
        return False, f"Clause '{cited_clause_ref}' was cited without a verbatim quote."

    clause_norm = _norm(clause_map[ref_key])
    quote_norm = _norm(cited_quote)

    if quote_norm in clause_norm:
        return True, "Exact substring match verified."

    # Allow minor punctuation/whitespace drift via SequenceMatcher on best window.
    ratio = SequenceMatcher(None, quote_norm, clause_norm).ratio()
    if ratio >= 0.85:
        return True, f"High-similarity match verified ({ratio:.2f})."

    return False, f"Quoted text does not match clause '{cited_clause_ref}'."


# --- Stage 1: Scope Extraction ---

def extract_scope_ledger(
    contract_text: str,
    model: str | None = None,
    log_to_db: bool = True,
) -> tuple[ScopeLedger, dict[str, Any]]:
    redacted, mapping = redact_pii(contract_text)
    system = (
        "You extract structured scope ledgers from freelance contracts, SOWs, or briefs.\n"
        "Rules:\n"
        "- Extract deliverables, explicit exclusions, revision_rounds (integer or null), deadline, and price.\n"
        "- Split the agreement into atomic clauses (C1, C2, ...) with VERBATIM text copied from the document.\n"
        "- Never invent deliverables, exclusions, or clauses not present in the source text."
    )
    ledger, metrics = call_json_llm(
        stage="extract_scope",
        system_prompt=system,
        user_prompt=f"Extract the scope ledger from this agreement:\n\n{redacted}",
        response_model=ScopeLedger,
        model=model,
        log_to_db=log_to_db,
    )
    # Restore any redacted PII in ledger fields so the freelancer sees their real contract text.
    ledger.deliverables = [restore_pii(d, mapping) or d for d in ledger.deliverables]
    ledger.exclusions = [restore_pii(e, mapping) or e for e in ledger.exclusions]
    ledger.deadline = restore_pii(ledger.deadline, mapping)
    ledger.price = restore_pii(ledger.price, mapping)
    for c in ledger.clauses:
        c.text = restore_pii(c.text, mapping) or c.text
    return ledger, metrics


# --- Stage 3: Request Classification ---

_FEW_SHOT_EXAMPLES = """
Examples:
1) Clauses: [C1 (deliverable): "Build a 5-page marketing website in Webflow."] [C2 (revision): "Includes 2 rounds of design revisions."]
   Client message: "Can you swap the hero photo on the homepage? This is our first round of edits."
   Output: {"verdict": "in_scope", "confidence": 0.94, "cited_clause_ref": "C2", "cited_quote": "Includes 2 rounds of design revisions.", "rationale": "A homepage image swap falls within the 2 included revision rounds."}

2) Clauses: [C1 (deliverable): "Build a 5-page marketing website in Webflow."] [C3 (exclusion): "Backend APIs and user login are excluded."]
   Client message: "Also could you add a customer portal where users log in and download invoices?"
   Output: {"verdict": "out_of_scope", "confidence": 0.97, "cited_clause_ref": "C3", "cited_quote": "Backend APIs and user login are excluded.", "rationale": "A customer login portal is explicitly excluded in C3."}

3) Clauses: [C1 (deliverable): "Design brand logo and color palette."]
   Client message: "Could you also polish our deck a bit before Friday?"
   Output: {"verdict": "ambiguous", "confidence": 0.65, "cited_clause_ref": "C1", "cited_quote": "Design brand logo and color palette.", "rationale": "Polishing a pitch deck is not mentioned in C1 and the requested effort is unclear."}
"""


def classify_request(
    message_redacted: str,
    retrieved_clauses: list[dict[str, Any]],
    recent_messages: list[dict[str, Any]] | None = None,
    few_shot: bool = True,
    model: str | None = None,
    log_to_db: bool = True,
) -> tuple[ClassificationResult, dict[str, Any]]:
    clause_lines = "\n".join(
        f"[{c['clause_ref']} ({c['category']})]: \"{c['text']}\"" for c in retrieved_clauses
    ) or "(No contract clauses retrieved.)"

    history_lines = ""
    if recent_messages:
        history_lines = "\nRecent conversation context:\n" + "\n".join(
            f"- {m.get('sender') or 'Client'}: {m.get('body_redacted', '')[:200]}" for m in recent_messages[:3]
        )

    system = (
        "You are ScopeGuard, an objective scope-creep judge for freelancers.\n"
        "Classify the client's message as: in_scope, ambiguous, or out_of_scope.\n"
        "Decision rules:\n"
        "- in_scope: clearly covered by a deliverable or included revision round.\n"
        "- out_of_scope: explicitly listed in exclusions, exceeds a hard numeric cap (e.g. 140 SKUs vs 25, 3500 words vs 1500), "
        "or asks for a clearly separate major deliverable (e.g. mobile app, SSO, Kubernetes, full checkout).\n"
        "- ambiguous: unmentioned gray-area requests ('could you also...', 'if it is quick', 'tweak a couple', "
        "'hop on a call', 'take a quick look', minor unmentioned add-ons or rush turnaround) where scope or effort needs clarification.\n"
        "- Always cite a clause_ref from the provided clauses and copy a VERBATIM substring into cited_quote.\n"
        "- If NO provided clause covers the request, set cited_clause_ref and cited_quote to null.\n"
        + (_FEW_SHOT_EXAMPLES if few_shot else "")
    )
    user = f"Retrieved contract clauses:\n{clause_lines}{history_lines}\n\nClient message to judge:\n{message_redacted}"
    return call_json_llm(
        stage="classify_request",
        system_prompt=system,
        user_prompt=user,
        response_model=ClassificationResult,
        model=model,
        log_to_db=log_to_db,
    )


# --- Stage 4: Effort & Price Estimation ---

def estimate_effort(
    message_redacted: str,
    similar_tasks: list[dict[str, Any]],
    hourly_rate: float,
    model: str | None = None,
    log_to_db: bool = True,
) -> tuple[EffortEstimate, dict[str, Any]]:
    task_lines = "\n".join(
        f"- \"{t['description']}\" -> {t['actual_hours']} hours" for t in similar_tasks
    ) or "(No past tasks logged yet.)"

    system = (
        "You estimate extra freelance hours and price for a client request.\n"
        "Ground your estimate in the freelancer's similar past tasks when provided.\n"
        "Compute suggested_price = midpoint(hours_min, hours_max) * hourly_rate, rounded to nearest dollar."
    )
    user = (
        f"Freelancer hourly rate: ${hourly_rate:.2f}/hr\n"
        f"Similar past tasks:\n{task_lines}\n\n"
        f"Client request:\n{message_redacted}"
    )
    return call_json_llm(
        stage="estimate_effort",
        system_prompt=system,
        user_prompt=user,
        response_model=EffortEstimate,
        model=model,
        log_to_db=log_to_db,
    )


# --- Stage 5: Controlled Drafting ---

def draft_response(
    message_redacted: str,
    verdict: Verdict,
    cited_clause_ref: str | None,
    cited_quote: str | None,
    rationale: str,
    effort: EffortEstimate | None,
    tone: Tone = "warm",
    model: str | None = None,
    log_to_db: bool = True,
) -> tuple[DraftOutput, dict[str, Any]]:
    tone_guide = {
        "warm": "friendly, collaborative, relationship-first, appreciative",
        "neutral": "clear, polite, matter-of-fact, concise",
        "firm": "professional, direct, boundary-clear without being rude",
    }[tone]

    clause_note = (
        f"Clause {cited_clause_ref}: \"{cited_quote}\""
        if cited_clause_ref and cited_quote
        else "Not covered in the signed agreement"
    )
    effort_note = (
        f"Estimated effort: {effort.hours_min}-{effort.hours_max} hours; Suggested add-on price: ${effort.suggested_price:.0f}"
        if effort
        else "No estimate attached"
    )

    system = (
        f"You draft short, human-sounding client replies for a freelancer in a {tone_guide} tone.\n"
        "Rules:\n"
        "- If verdict is 'out_of_scope': write a polite reply referencing the agreed scope AND produce a concise "
        "change_order block (Scope Addition, Estimated Hours, Add-on Fee, Timeline Impact, Approval line).\n"
        "- If verdict is 'ambiguous': write a brief clarifying-question reply to confirm what the client needs before quoting; set change_order to null.\n"
        "- If verdict is 'in_scope': write a short confirmation reply; set change_order to null.\n"
        "- Never give legal advice or use threatening legal language."
    )
    user = (
        f"Verdict: {verdict}\n"
        f"Grounding: {clause_note}\n"
        f"Rationale: {rationale}\n"
        f"{effort_note}\n\n"
        f"Client message:\n{message_redacted}"
    )
    return call_json_llm(
        stage="draft_response",
        system_prompt=system,
        user_prompt=user,
        response_model=DraftOutput,
        model=model,
        temperature=0.3,
        log_to_db=log_to_db,
    )


# --- Full Message Check Orchestrator (Stages 2–6) ---

def run_message_check(
    message_text: str,
    all_clauses: list[dict[str, Any]],
    retrieved_clauses: list[dict[str, Any]],
    similar_tasks: list[dict[str, Any]],
    hourly_rate: float,
    recent_messages: list[dict[str, Any]] | None = None,
    tone: Tone = "warm",
    use_verifier: bool = True,
    few_shot: bool = True,
    confidence_threshold: float | None = None,
    model: str | None = None,
    log_to_db: bool = True,
) -> dict[str, Any]:
    """Run PII redaction -> classification -> verifier/abstention -> effort -> drafting -> restore."""
    threshold = (
        confidence_threshold
        if confidence_threshold is not None
        else float(os.getenv("CONFIDENCE_THRESHOLD", "0.70"))
    )
    body_redacted, pii_map = redact_pii(message_text)

    cls, cls_metrics = classify_request(
        message_redacted=body_redacted,
        retrieved_clauses=retrieved_clauses,
        recent_messages=recent_messages,
        few_shot=few_shot,
        model=model,
        log_to_db=log_to_db,
    )

    verdict: Verdict = cls.verdict
    cited_ref = cls.cited_clause_ref
    cited_quote = cls.cited_quote
    rationale = cls.rationale
    verified = True

    if use_verifier:
        verified, verify_note = verify_citation(cited_ref, cited_quote, all_clauses)
        if not verified:
            verdict = "ambiguous"
            cited_ref = None
            cited_quote = None
            rationale = f"{rationale} [Guardrail: {verify_note}]"
        elif cls.confidence < threshold and verdict != "ambiguous":
            verdict = "ambiguous"
            rationale = f"{rationale} [Guardrail: confidence {cls.confidence:.2f} below {threshold:.2f}; requesting clarification.]"

    effort: EffortEstimate | None = None
    if verdict in ("out_of_scope", "ambiguous"):
        effort, _ = estimate_effort(
            message_redacted=body_redacted,
            similar_tasks=similar_tasks,
            hourly_rate=hourly_rate,
            model=model,
            log_to_db=log_to_db,
        )

    draft, _ = draft_response(
        message_redacted=body_redacted,
        verdict=verdict,
        cited_clause_ref=cited_ref,
        cited_quote=cited_quote,
        rationale=rationale,
        effort=effort,
        tone=tone,
        model=model,
        log_to_db=log_to_db,
    )

    return {
        "body_redacted": body_redacted,
        "verdict": verdict,
        "confidence": cls.confidence,
        "cited_clause_ref": cited_ref,
        "cited_quote": cited_quote,
        "rationale": rationale,
        "verified": verified,
        "est_hours_min": effort.hours_min if effort else None,
        "est_hours_max": effort.hours_max if effort else None,
        "est_price": effort.suggested_price if effort else None,
        "draft_reply": restore_pii(draft.reply, pii_map),
        "draft_change_order": restore_pii(draft.change_order, pii_map),
        "tone": tone,
        "metrics": cls_metrics,
    }
