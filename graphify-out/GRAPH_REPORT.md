# Graph Report - ScopeGuard  (2026-11-30)

## Corpus Check
- 33 files · ~20,903 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: .jsonl 6, .example 1, (none) 1)

## Summary
- 324 nodes · 639 edges · 17 communities (15 shown, 2 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 10 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `13549436`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- main.py
- api.ts
- eval_classification.py
- pipeline.py
- package.json
- db
- db.py
- compilerOptions
- gmail.py
- ScopeGuard — Live Evaluation Results
- pdf_extract.py
- ScopeGuard
- scopeguard-backend
- ScopeGuard — Competitor Feature Audit
- ScopeGuard — Customer Interview & 1-Week Pilot Kit
- build_presentation.py
- build_report_docx.py

## God Nodes (most connected - your core abstractions)
1. `get_conn()` - 26 edges
2. `_current_user()` - 19 edges
3. `run_message_check()` - 14 edges
4. `call_json_llm()` - 12 edges
5. `_process_and_store_message()` - 10 edges
6. `draft_response()` - 10 edges
7. `compilerOptions` - 10 edges
8. `embed_texts()` - 9 edges
9. `App()` - 9 edges
10. `extract_scope_ledger()` - 9 edges

## Surprising Connections (you probably didn't know these)
- `_top_clauses()` --calls--> `embed_texts()`  [INFERRED]
  eval/eval_classification.py → backend/llm.py
- `generate_batch()` --calls--> `call_json_llm()`  [INFERRED]
  eval/generate_synthetic.py → backend/llm.py
- `evaluate()` --calls--> `classify_request()`  [INFERRED]
  eval/eval_classification.py → backend/pipeline.py
- `evaluate()` --calls--> `verify_citation()`  [INFERRED]
  eval/eval_classification.py → backend/pipeline.py
- `evaluate()` --calls--> `extract_scope_ledger()`  [INFERRED]
  eval/eval_extraction.py → backend/pipeline.py

## Import Cycles
- None detected.

## Communities (17 total, 2 thin omitted)

### Community 0 - "main.py"
Cohesion: 0.14
Nodes (27): get_conn(), hybrid_retrieve_clauses(), retrieve_similar_tasks(), embed_texts(), add_past_task(), analytics(), auth_google_callback(), check_pasted_message() (+19 more)

### Community 1 - "api.ts"
Cohesion: 0.09
Nodes (20): Analytics, api, CheckedMessage, ClauseItem, PastTask, Project, ScopeLedger, Tone (+12 more)

### Community 2 - "eval_classification.py"
Cohesion: 0.09
Nodes (16): main(), _cosine(), evaluate(), _macro_f1(), _top_clauses(), evaluate(), evaluate(), _f1() (+8 more)

### Community 3 - "pipeline.py"
Cohesion: 0.12
Nodes (18): ClassificationResult, classify_request(), ClauseItem, draft_response(), DraftOutput, EffortEstimate, estimate_effort(), extract_scope_ledger() (+10 more)

### Community 4 - "package.json"
Cohesion: 0.09
Nodes (27): dependencies, react@^19.0.0, react-dom@^19.0.0, devDependencies, tailwindcss@^4.0.0, @tailwindcss/vite@^4.0.0, @types/react@^19.0.0, @types/react-dom@^19.0.0 (+19 more)

### Community 5 - "db"
Cohesion: 0.12
Nodes (16): environment, healthcheck, image, ports, volumes, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER (+8 more)

### Community 6 - "db.py"
Cohesion: 0.09
Nodes (12): close_pool(), _configure_conn(), get_or_create_user(), get_pool(), init_schema(), log_llm_call(), call_json_llm(), estimate_cost() (+4 more)

### Community 7 - "compilerOptions"
Cohesion: 0.17
Nodes (11): compilerOptions, jsx, lib, module, moduleResolution, noEmit, skipLibCheck, strict (+3 more)

### Community 8 - "gmail.py"
Cohesion: 0.25
Nodes (7): build_auth_url(), _decode_body(), exchange_code_for_tokens(), fetch_client_messages(), is_gmail_configured(), refresh_access_token(), auth_google()

### Community 9 - "ScopeGuard — Live Evaluation Results"
Cohesion: 0.29
Nodes (6): 1. Summary vs. Proposal Targets, 2. Stage 1 — Scope Extraction Breakdown (`contracts_20.jsonl`), 3. Stage 3 — Classification & Ablation Comparison (`messages_test_100.jsonl`), 4. Remaining Commands to Run (Once Daily Quota Resets / With `[eval]` Extras), Error Analysis & Prompt Iteration, ScopeGuard — Live Evaluation Results

### Community 11 - "ScopeGuard"
Cohesion: 0.50
Nodes (3): Quick Start, ScopeGuard, Tests & Evaluation

### Community 13 - "ScopeGuard — Competitor Feature Audit"
Cohesion: 0.40
Nodes (4): Feature Comparison Matrix, Positioning Takeaway, ScopeGuard — Competitor Feature Audit, Summary Finding

### Community 14 - "ScopeGuard — Customer Interview & 1-Week Pilot Kit"
Cohesion: 0.40
Nodes (4): 1. 10-Freelancer Discovery Interview Script (10–15 min), 2. One-Week Pilot Protocol (5–8 Freelancers), 3. Blinded Draft Quality Rating Sheet (6 Freelancers), ScopeGuard — Customer Interview & 1-Week Pilot Kit

### Community 15 - "build_presentation.py"
Cohesion: 0.18
Nodes (7): add_blank(), add_card(), add_footer(), add_header(), add_table(), build(), new_prs()

### Community 16 - "build_report_docx.py"
Cohesion: 0.22
Nodes (7): add_body(), add_bullet(), add_heading(), add_table(), build(), _set_cell_margins(), _shade()

## Knowledge Gaps
- **1 isolated node(s):** `scopeguard-backend`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 126 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **2 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `get_conn()` connect `main.py` to `pipeline.py`, `db.py`?**
  _High betweenness centrality (0.020) - this node is a cross-community bridge._
- **What connects `scopeguard-backend` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `main.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13588850174216027 - nodes in this community are weakly interconnected._
- **Why does `react` connect `api.ts` to `package.json`?**
  _High betweenness centrality (0.020) - this node is a cross-community bridge._
- **Should `api.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.08974358974358974 - nodes in this community are weakly interconnected._
- **Why does `run_message_check()` connect `pipeline.py` to `main.py`?**
  _High betweenness centrality (0.015) - this node is a cross-community bridge._
- **Should `eval_classification.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08658536585365853 - nodes in this community are weakly interconnected._