"""Generate ScopeGuard_Presentation.pptx (10 widescreen slides matching rubric guidelines)."""
from __future__ import annotations

from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

OUT = Path(__file__).resolve().parent / "ScopeGuard_Presentation.pptx"

NAVY = RGBColor(15, 23, 42)      # slate-900
INDIGO = RGBColor(79, 70, 229)   # indigo-600
SLATE = RGBColor(71, 85, 105)    # slate-600
LIGHT_BG = RGBColor(248, 250, 252)
CARD_BG = RGBColor(255, 255, 255)
BORDER = RGBColor(226, 232, 240)
GREEN = RGBColor(5, 150, 105)
AMBER = RGBColor(217, 119, 6)
ROSE = RGBColor(225, 29, 72)
WHITE = RGBColor(255, 255, 255)


def new_prs() -> Presentation:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    return prs


def add_blank(prs: Presentation, dark: bool = False):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.background.fill
    bg.solid()
    bg.fore_color.rgb = NAVY if dark else LIGHT_BG
    return slide


def add_header(slide, kicker: str, title: str, dark: bool = False):
    kb = slide.shapes.add_textbox(Inches(0.7), Inches(0.45), Inches(11.9), Inches(0.35))
    kp = kb.text_frame.paragraphs[0]
    kp.text = kicker.upper()
    kp.font.size = Pt(11)
    kp.font.bold = True
    kp.font.color.rgb = RGBColor(165, 180, 252) if dark else INDIGO

    tb = slide.shapes.add_textbox(Inches(0.7), Inches(0.78), Inches(11.9), Inches(0.75))
    tp = tb.text_frame.paragraphs[0]
    tp.text = title
    tp.font.size = Pt(28)
    tp.font.bold = True
    tp.font.color.rgb = WHITE if dark else NAVY


def add_footer(slide, page: int, total: int, dark: bool = False):
    fb = slide.shapes.add_textbox(Inches(0.7), Inches(7.05), Inches(11.9), Inches(0.3))
    fp = fb.text_frame.paragraphs[0]
    fp.text = f"ScopeGuard  ·  GenAI Project Presentation  ·  {page} / {total}"
    fp.font.size = Pt(10)
    fp.font.color.rgb = RGBColor(148, 163, 184) if dark else SLATE


def add_card(slide, left: float, top: float, w: float, h: float, title: str, bullets: list[str], accent: RGBColor = INDIGO):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = CARD_BG
    shape.line.color.rgb = BORDER
    shape.line.width = Pt(1)

    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(w), Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = accent
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(left + 0.22), Inches(top + 0.2), Inches(w - 0.44), Inches(h - 0.3))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = title
    p0.font.size = Pt(16)
    p0.font.bold = True
    p0.font.color.rgb = NAVY
    p0.space_after = Pt(8)

    for b in bullets:
        p = tf.add_paragraph()
        p.text = f"•  {b}"
        p.font.size = Pt(13)
        p.font.color.rgb = SLATE
        p.space_after = Pt(5)


def add_table(slide, left: float, top: float, w: float, h: float, headers: list[str], rows: list[list[str]]):
    tbl_shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(w), Inches(h))
    tbl = tbl_shape.table
    for j, hdr in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        p = cell.text_frame.paragraphs[0]
        p.text = hdr
        p.font.size = Pt(12)
        p.font.bold = True
        p.font.color.rgb = WHITE

    for i, row in enumerate(rows, 1):
        bg = RGBColor(238, 242, 255) if i == len(rows) and "ScopeGuard" in row[0] else (WHITE if i % 2 else LIGHT_BG)
        for j, val in enumerate(row):
            cell = tbl.cell(i, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.size = Pt(11.5)
            p.font.bold = (j == 0) or ("ScopeGuard" in row[0])
            p.font.color.rgb = INDIGO if ("ScopeGuard" in row[0] and j == 0) else NAVY


def build():
    prs = new_prs()
    TOTAL = 10

    # Slide 1: Problem & Introduction (1 slide)
    s1 = add_blank(prs, dark=True)
    add_header(s1, "1 · Problem & Introduction", "ScopeGuard: Stopping Unpaid Freelance Scope Creep Before Work Begins", dark=True)
    stats = [
        ("70.9%", "UK freelancers say unpaid work is expected; 42% work 5+ unpaid hrs/wk (2026 survey)"),
        ("57%", "Service providers lose $1,000–$5,000/mo to unbilled scope creep; only 1% bill 100% (Ignition)"),
        ("$1.76B", "Pakistan FY26 freelance earnings (~3M freelancers), mostly fixed-price & rating-sensitive"),
    ]
    for idx, (big, desc) in enumerate(stats):
        x = 0.7 + idx * 4.05
        box = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(1.95), Inches(3.85), Inches(2.2))
        box.fill.solid()
        box.fill.fore_color.rgb = RGBColor(30, 41, 59)
        box.line.color.rgb = RGBColor(51, 65, 85)
        tf = box.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.text = big
        p1.font.size = Pt(40)
        p1.font.bold = True
        p1.font.color.rgb = RGBColor(129, 140, 248)
        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.size = Pt(13)
        p2.font.color.rgb = RGBColor(226, 232, 240)
        p2.space_before = Pt(8)

    why = s1.shapes.add_textbox(Inches(0.7), Inches(4.6), Inches(11.9), Inches(1.9))
    wtf = why.text_frame
    wtf.word_wrap = True
    wp = wtf.paragraphs[0]
    wp.text = "Why It Happens (Structural Gap):"
    wp.font.size = Pt(16)
    wp.font.bold = True
    wp.font.color.rgb = WHITE
    for line in [
        "Client requests arrive informally across email and chat ('could you also add...'), disconnected from the signed SOW.",
        "Fixed-price freelancers fear bad platform ratings and awkward pushback, so they silently absorb extra hours.",
        "Rule-based checkers fail on informal, ambiguous client messages — GenAI grounded in a confirmed scope ledger solves it.",
    ]:
        p = wtf.add_paragraph()
        p.text = f"→  {line}"
        p.font.size = Pt(14)
        p.font.color.rgb = RGBColor(203, 213, 225)
        p.space_before = Pt(6)
    add_footer(s1, 1, TOTAL, dark=True)

    # Slide 2: Competitor Gap Table (1 slide)
    s2 = add_blank(prs)
    add_header(s2, "2 · Market Gap", "Existing Freelance Suites Track Hours After the Fact — None Catch Scope Creep in Chat")
    add_table(
        s2, 0.7, 1.7, 11.9, 4.3,
        ["Tool", "Upfront SOW", "Confirmed Scope Ledger", "Checks Client Messages", "Verified Clause Citation", "Auto Change-Order Draft"],
        [
            ["Hello Bonsai", "Yes", "No", "No (manual budget track)", "No", "No (manual invoice)"],
            ["HoneyBook", "Yes (Smart Files)", "No", "No (generic AI reply)", "No", "No (manual add-on)"],
            ["Moxie", "Yes", "No", "No (task/time track)", "No", "No (manual quote)"],
            ["Dubsado", "Yes (custom forms)", "No", "No (native timer)", "No", "No (manual form)"],
            ["ScopeGuard", "Imports PDF/text", "Yes (JSON + pgvector)", "Yes (Gmail + paste)", "Yes (deterministic)", "Yes (tone + price)"],
        ],
    )
    note = s2.shapes.add_textbox(Inches(0.7), Inches(6.25), Inches(11.9), Inches(0.6))
    np = note.text_frame.paragraphs[0]
    np.text = "Business Model: Freemium ($0 Free / $9 Pro / $29 Agency). At $15/hr, catching 0.6 unbilled hours/month pays for Pro; Groq unit cost is ~$0.013/active user/month."
    np.font.size = Pt(13)
    np.font.bold = True
    np.font.color.rgb = SLATE
    add_footer(s2, 2, TOTAL)

    # Slide 3: What It Does + User Scenario (1 slide)
    s3 = add_blank(prs)
    add_header(s3, "3 · Product & Scenario", "One-Sentence Pitch & Real Freelancer Walkthrough")
    pitch = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.7), Inches(1.65), Inches(11.9), Inches(1.05))
    pitch.fill.solid()
    pitch.fill.fore_color.rgb = INDIGO
    pitch.line.fill.background()
    ptf = pitch.text_frame
    ptf.word_wrap = True
    pp = ptf.paragraphs[0]
    pp.text = "ScopeGuard reads a freelancer's signed contract and client messages, flags out-of-scope requests with verified clause citations, and drafts a polite, priced change order before unpaid work begins."
    pp.font.size = Pt(16.5)
    pp.font.bold = True
    pp.font.color.rgb = WHITE
    pp.alignment = PP_ALIGN.CENTER

    steps = [
        ("1. Import & Confirm", ["Freelancer uploads Acme Webflow SOW ($1,200, 5 pages, 2 revisions).", "Clause C3 excludes 'Backend APIs & user authentication'.", "Freelancer reviews & confirms the Scope Ledger."], INDIGO),
        ("2. Client Asks Extra", ["Sarah emails: 'Could you also add a client login portal where customers download PDF invoices?'", "Arrives via Gmail sync or quick paste."], AMBER),
        ("3. Verified Flag + Price", ["Flagged OUT OF SCOPE (96% conf).", "Quotes Clause C3 verbatim (verified).", "Retrieves similar past task (10h auth build) → estimates 8–12h ($250)."], ROSE),
        ("4. Human-Approved Action", ["Drafts warm reply + structured Change Order (+4 days, $250).", "Freelancer picks tone (warm/neutral/firm), edits, and copies.", "Nothing is ever auto-sent."], GREEN),
    ]
    for idx, (t, b, col) in enumerate(steps):
        add_card(s3, 0.7 + idx * 3.02, 3.05, 2.85, 3.65, t, b, accent=col)
    add_footer(s3, 3, TOTAL)

    # Slide 4: Technique & Why It Beats Alternatives (1 of 2)
    s4 = add_blank(prs)
    add_header(s4, "4 · AI Technique & Rationale", "6-Stage Retrieval-Grounded Pipeline Beats Rules & Plain LLMs")
    add_card(
        s4, 0.7, 1.7, 5.8, 4.95,
        "Implemented 6-Stage Pipeline",
        [
            "Stage 1 (Extraction): PyMuPDF + Tesseract OCR → Groq JSON-schema Scope Ledger (confirmed by freelancer).",
            "Stage 2 (Hybrid Retrieval): Local fastembed (BAAI/bge-small-en-v1.5, 384-dim) + Postgres pgvector cosine & tsvector fused with RRF.",
            "Stage 3 (Classification): Few-shot retrieval-grounded LLM judge (Groq openai/gpt-oss-120b / 20b) → in_scope / ambiguous / out_of_scope.",
            "Stage 4 (Effort & Price): pgvector retrieval over freelancer's past_tasks + LLM range reasoning.",
            "Stage 5 (Drafting): Controlled generation (warm/neutral/firm) for reply + change order.",
            "Stage 6 (Guardrails): Reversible PII redaction + deterministic clause verifier + confidence abstention.",
        ],
        INDIGO,
    )
    add_card(
        s4, 6.8, 1.7, 5.8, 4.95,
        "Why It Beats Alternatives",
        [
            "vs. Rule-based / Regex: Cannot interpret informal asks ('polish our deck', 'add a quick login portal').",
            "vs. Ungrounded LLM (proven in our ablation): Without retrieved ledger clauses, Macro-F1 collapses from 0.726 → 0.301 (-0.425 F1).",
            "vs. Pure Vector Search: Hybrid RRF (pgvector + tsvector) catches exact clause terms ('25 products', 'SSO/SAML') alongside semantics.",
            "vs. Heavy Frameworks: Direct Groq SDK + local ONNX embeddings → $0.23–$0.32 per 1,000 msgs, zero LangChain/Qdrant overhead.",
        ],
        GREEN,
    )
    add_footer(s4, 4, TOTAL)

    # Slide 5: Data Plan & Live Evaluation Metrics (2 of 2)
    s5 = add_blank(prs)
    add_header(s5, "5 · Data Plan & Measured Metrics", "Live Evaluation Results Against Proposal Targets")
    add_table(
        s5, 0.7, 1.65, 11.9, 3.65,
        ["Measure", "Dataset / Method", "Measured Result", "Target", "Status"],
        [
            ["Scope Extraction", "20 contracts (contracts_20.jsonl), 120b", "0.887 Overall Field F1 (Price 1.00, Deadline 0.95)", "≥ 0.85", "PASS"],
            ["Effort Estimation", "20 tasks (tasks_20.jsonl), history-grounded", "9.7% Mean Absolute % Error (MAPE)", "≤ 30%", "PASS"],
            ["Clause Citation Validity", "100 test messages + deterministic verifier", "100.0% valid verbatim citations", "≥ 95%", "PASS"],
            ["Classification (v1 prompt)", "100 test messages (20b / 120b + retrieval)", "0.726 (20b) / 0.687 (120b) — v2 fix live", "≥ 0.80", "Iterated"],
            ["Ablation: -retrieval", "100 test messages (20b, no clauses)", "0.301 Macro-F1 (-0.425 drop)", "—", "Proves RAG"],
            ["Unit Inference Cost", "Logged via llm_logs on Groq", "$0.226 – $0.320 / 1,000 msgs (~$0.013/user/mo)", "< $1/mo", "PASS"],
        ],
    )
    add_card(
        s5, 0.7, 5.5, 11.9, 1.35,
        "Error Analysis & Data Plan Note",
        [
            "v1 error analysis showed models over-flagged 'ambiguous' asks as 'out_of_scope'; v2 prompt sharpened decision rules (jumped 2/7 → 6/7 on ambiguous checkpoints before 200k/day free-tier cap). DeBERTa-v3-small script & synthetic generator ready in eval/.",
        ],
        AMBER,
    )
    add_footer(s5, 5, TOTAL)

    # Slide 6: GenAI-Specific System Requirements (1 of 2)
    s6 = add_blank(prs)
    add_header(s6, "6 · GenAI System Requirements", "Requirements Specific to Generative AI Behavior")
    reqs = [
        ("Abstention & Uncertainty", ["Confidence < 0.70 automatically downgrades verdict to 'ambiguous'.", "Never emits a silent verdict: always generates a clarifying-question draft."], INDIGO),
        ("Zero Hallucinated Citations", ["Every cited clause_ref must exist in the project's confirmed ledger.", "Quoted text must match verbatim (substring or ≥ 0.85 SequenceMatcher); otherwise abstains."], ROSE),
        ("Fairness & Tone Neutrality", ["Drafts avoid threatening legal language or cultural bias; user picks warm/neutral/firm.", "Explicit disclaimer: 'ScopeGuard is an AI assistant, not a lawyer.'"], GREEN),
        ("Privacy & Data Minimization", ["Reversible PII redaction (emails, phones, IBANs, cards) runs BEFORE external LLM calls.", "One-click hard delete (ON DELETE CASCADE); zero training on user data."], AMBER),
    ]
    positions = [(0.7, 1.7), (6.8, 1.7), (0.7, 4.35), (6.8, 4.35)]
    for (x, y), (t, b, c) in zip(positions, reqs):
        add_card(s6, x, y, 5.8, 2.4, t, b, accent=c)
    add_footer(s6, 6, TOTAL)

    # Slide 7: Implemented System Architecture (2 of 2)
    s7 = add_blank(prs)
    add_header(s7, "7 · Implemented Architecture", "Only Components Actually Built & Running in ScopeGuard")
    boxes = [
        (0.7, 1.8, 2.5, 1.4, "React + Vite UI", "4 views: Projects/Ledger,\nChecker, Past Tasks,\nDashboard", INDIGO),
        (3.55, 1.8, 2.7, 1.4, "FastAPI Backend", "REST API + Gmail OAuth\n(read-only BackgroundTasks)\n+ PyMuPDF/OCR", NAVY),
        (6.6, 1.8, 2.8, 1.4, "Guardrail Layer", "Pre-LLM PII Redactor\nPost-LLM Clause Verifier\nConfidence Gate (<0.70)", ROSE),
        (9.75, 1.8, 2.85, 1.4, "Groq LLM + Local Embed", "openai/gpt-oss-120b/20b\nJSON Schema Outputs\nfastembed (384-dim ONNX)", GREEN),
    ]
    for x, y, w, h, title, sub, col in boxes:
        sh = s7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
        sh.fill.solid()
        sh.fill.fore_color.rgb = col
        sh.line.fill.background()
        tf = sh.text_frame
        tf.word_wrap = True
        p0 = tf.paragraphs[0]
        p0.text = title
        p0.font.size = Pt(14)
        p0.font.bold = True
        p0.font.color.rgb = WHITE
        p0.alignment = PP_ALIGN.CENTER
        p1 = tf.add_paragraph()
        p1.text = sub
        p1.font.size = Pt(11)
        p1.font.color.rgb = RGBColor(226, 232, 240)
        p1.alignment = PP_ALIGN.CENTER
        p1.space_before = Pt(6)

    db_box = s7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.7), Inches(3.75), Inches(11.9), Inches(1.45))
    db_box.fill.solid()
    db_box.fill.fore_color.rgb = CARD_BG
    db_box.line.color.rgb = INDIGO
    db_box.line.width = Pt(1.5)
    dtf = db_box.text_frame
    dtf.word_wrap = True
    dp0 = dtf.paragraphs[0]
    dp0.text = "PostgreSQL 16 + pgvector (Docker, 6 Tables — Single Data & Search Layer)"
    dp0.font.size = Pt(15)
    dp0.font.bold = True
    dp0.font.color.rgb = NAVY
    dp1 = dtf.add_paragraph()
    dp1.text = "users  |  projects (JSONB ledger)  |  clauses (vector(384) + tsvector GIN -> RRF hybrid search)  |  messages (verdicts, drafts, dismissed)  |  past_tasks (vector(384))  |  llm_logs (tokens, latency, cost)"
    dp1.font.size = Pt(12.5)
    dp1.font.color.rgb = SLATE
    dp1.space_before = Pt(6)

    add_card(
        s7, 0.7, 5.45, 11.9, 1.35,
        "Deliberately Excluded (Not Claimed in Architecture)",
        ["No auto-email sending, no Celery/Redis broker, no LangChain/external vector DB, no invoicing/e-signatures, no NER/Presidio (regex PII redaction documented as a shortcut)."],
        SLATE,
    )
    add_footer(s7, 7, TOTAL)

    # Slide 8: What Happens When the AI Is Wrong (1 of 2)
    s8 = add_blank(prs)
    add_header(s8, "8 · Failure Modes & Recovery", "What Happens When the AI Is Wrong? (Built-In Safety Net)")
    add_table(
        s8, 0.7, 1.7, 11.9, 4.9,
        ["AI Failure Mode", "Detection Mechanism", "System Behavior / Recovery"],
        [
            ["Hallucinated or misquoted contract clause", "Deterministic verify_citation() checks clause_ref + substring/fuzzy match (≥0.85)", "Sets verified=False, strips fabricated quote, downgrades to 'ambiguous' with clarifying draft."],
            ["Uncertain / vague client ask ('could you also...')", "Confidence threshold (< 0.70) + explicit 'ambiguous' class", "Abstains from accusing client of scope creep; drafts polite clarifying question."],
            ["False alarm (flags in-scope work as creep)", "Freelancer verifies quoted clause in seconds", "One-click 'Dismiss false alarm' excludes it from revenue/hours stats & logs feedback."],
            ["Inaccurate effort / price estimate", "Grounded in similar past_tasks; shown as min–max range", "Freelancer edits hours/price before copying; logging completed tasks improves future estimates."],
            ["Prompt injection inside a client email", "PII redaction + JSON schema validation + clause verifier", "Cannot trigger actions (no auto-send, read-only Gmail); any fake citation fails verification."],
        ],
    )
    add_footer(s8, 8, TOTAL)

    # Slide 9: Human-in-the-Loop & Unit Test Proof (2 of 2)
    s9 = add_blank(prs)
    add_header(s9, "9 · Trust Boundaries & Verification", "Keeping the Freelancer in Control at Every Step")
    add_card(
        s9, 0.7, 1.75, 5.8, 4.8,
        "3 Mandatory Human Checkpoints",
        [
            "Checkpoint 1 — Confirm Scope Ledger: Extracted deliverables, exclusions, and clauses are editable before indexing into pgvector.",
            "Checkpoint 2 — Verify Citation in Seconds: Every flag shows the exact verbatim clause quote and verification badge.",
            "Checkpoint 3 — Approve Before Sending: ScopeGuard only drafts text to copy; Gmail integration is strictly gmail.readonly.",
        ],
        INDIGO,
    )
    add_card(
        s9, 6.8, 1.75, 5.8, 4.8,
        "Automated Guardrail Verification (pytest)",
        [
            "test_pii_redaction_and_restore: Confirms emails, phones, and IBANs are scrubbed pre-LLM and restored cleanly in drafts.",
            "test_verify_citation_exact_fuzzy_and_hallucination: Catches fake clause IDs and fabricated quotes.",
            "test_run_message_check_downgrades_unverified_citation: Proves an unverified out_of_scope prediction is downgraded to ambiguous.",
            "test_pdf_extraction_digital_pdf & test_api_health: End-to-end parser & API smoke checks (5/5 passing).",
        ],
        GREEN,
    )
    add_footer(s9, 9, TOTAL)

    # Slide 10: Live Demo Walkthrough (4-5 min)
    s10 = add_blank(prs, dark=True)
    add_header(s10, "10 · Live Prototype Demo (4–5 min)", "End-to-End Walkthrough on Running App (localhost:5173)", dark=True)
    demo_steps = [
        ("0:00 – 1:00", "Projects & Scope Ledger", "Upload or paste a contract → Groq extracts JSON ledger + clauses → review & click 'Confirm & Index Scope Ledger'."),
        ("1:00 – 2:45", "Message Checker + Guardrails", "Paste an out-of-scope request (e.g. Stripe checkout / login portal) → show verified Clause C3 citation, 8–12h estimate, and tone switcher (warm / neutral / firm) + Change Order."),
        ("2:45 – 3:45", "Ambiguous & False-Alarm Handling", "Paste a vague ask ('polish our pitch deck') → show clarifying-question draft; click 'Dismiss false alarm' to show instant feedback loop."),
        ("3:45 – 4:45", "Past Tasks & Analytics Dashboard", "Log a completed task (pgvector learning) → open Dashboard showing hours caught, revenue recovered, dismissed count, and real Groq inference cost."),
    ]
    for idx, (tm, heading, detail) in enumerate(demo_steps):
        y = 1.85 + idx * 1.2
        bar = s10.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.7), Inches(y), Inches(11.9), Inches(1.02))
        bar.fill.solid()
        bar.fill.fore_color.rgb = RGBColor(30, 41, 59)
        bar.line.color.rgb = RGBColor(79, 70, 229)
        tf = bar.text_frame
        tf.word_wrap = True
        p0 = tf.paragraphs[0]
        p0.text = f"{tm}   |   {heading}"
        p0.font.size = Pt(15)
        p0.font.bold = True
        p0.font.color.rgb = RGBColor(165, 180, 252)
        p1 = tf.add_paragraph()
        p1.text = detail
        p1.font.size = Pt(13)
        p1.font.color.rgb = RGBColor(226, 232, 240)
        p1.space_before = Pt(3)
    add_footer(s10, 10, TOTAL, dark=True)

    prs.save(str(OUT))
    print(f"Saved presentation ({len(prs.slides)} slides) -> {OUT}")


if __name__ == "__main__":
    build()
