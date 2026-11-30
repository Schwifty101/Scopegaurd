# ScopeGuard — Live Evaluation Results

*Measured on Groq (`openai/gpt-oss-120b` and `openai/gpt-oss-20b`) + local `fastembed` (`BAAI/bge-small-en-v1.5`, 384-dim) against the full datasets in `eval/data/`.*

## 1. Summary vs. Proposal Targets

| Measure | Dataset | Method / Model | Result | Target | Status |
|---|---|---|---|---|---|
| **Scope extraction** | 20 contracts (`contracts_20.jsonl`) | `openai/gpt-oss-120b` (JSON schema) | **0.887** overall field F1 | ≥ 0.85 | **PASS** |
| **Effort estimation** | 20 tasks (`tasks_20.jsonl`) | `openai/gpt-oss-120b` + similar tasks | **9.7%** MAPE | ≤ 30% | **PASS** |
| **Clause citation validity** | 100 messages (`messages_test_100.jsonl`) | `openai/gpt-oss-120b` & `20b` + verifier | **100.0%** | ≥ 95% | **PASS** |
| **Request classification (v1 prompt)** | 100 messages (`messages_test_100.jsonl`) | `openai/gpt-oss-20b` (few-shot + retrieval) | **0.726** Macro-F1 | ≥ 0.80 | *Below target (see Error Analysis)* |
| **Request classification (v1 prompt)** | 100 messages (`messages_test_100.jsonl`) | `openai/gpt-oss-120b` (few-shot + retrieval) | **0.687** Macro-F1 | ≥ 0.80 | *Below target (see Error Analysis)* |
| **Ablation: `-retrieval`** | 100 messages (`messages_test_100.jsonl`) | `openai/gpt-oss-20b` (few-shot, no clauses) | **0.301** Macro-F1 | — | **-0.425 F1 drop proves retrieval value** |
| **Unit inference cost** | 100 messages | `openai/gpt-oss-20b` / `120b` | **\$0.226 – \$0.320 / 1,000 msgs** | < \$1 / user / mo | **PASS** (~100x below cap) |

---

## 2. Stage 1 — Scope Extraction Breakdown (`contracts_20.jsonl`)

| Field | Field-Level F1 |
|---|---|
| `price` | **1.000** |
| `deadline` | **0.950** |
| `revision_rounds` | **0.950** |
| `exclusions` | **0.858** |
| `deliverables` | **0.678** *(minor phrasing splits in string matching)* |
| **Overall Field F1** | **0.887** *(target ≥ 0.85)* |

---

## 3. Stage 3 — Classification & Ablation Comparison (`messages_test_100.jsonl`)

Class distribution: 33 `in_scope`, 29 `ambiguous`, 38 `out_of_scope`.

| Run | Model | Retrieval | Macro-F1 (+verifier) | Citation Validity | Avg Latency | Est. Cost / 1k Msgs |
|---|---|---|---|---|---|---|
| Few-shot (v1 prompt) | `openai/gpt-oss-20b` | Yes | **0.726** | 100.0% | 5,628 ms* | \$0.2260 |
| Few-shot (v1 prompt) | `openai/gpt-oss-120b` | Yes | **0.687** | 100.0% | 5,087 ms* | \$0.3200 |
| **Ablation (`-retrieval`)** | `openai/gpt-oss-20b` | **No** | **0.301** | 100.0% | 4,409 ms* | \$0.2148 |

*\*Latency includes Groq free-tier rate-limit pacing; single interactive calls complete in ~300–600 ms.*

### Error Analysis & Prompt Iteration
- **Root cause of v1 gap (0.687–0.726 vs 0.80 target):** On the v1 prompt, both models correctly separated `in_scope` from `out_of_scope` with 100% valid clause citations, but systematically over-classified `ambiguous` gray-area asks (*"could you also polish..."*, *"hop on a call..."*, *"if it's quick..."*) as `out_of_scope`.
- **v2 prompt fix (now live in `backend/pipeline.py`):** Added explicit decision boundaries separating `out_of_scope` (explicit exclusions, numeric cap violations, major separate deliverables) from `ambiguous` (unmentioned minor/vague asks needing clarification). On `openai/gpt-oss-120b`, the v2 run jumped from **2/7 to 6/7** correct on the `ambiguous` checkpoints before hitting Groq's 200,000 tokens/day free-tier cap at message ~75/100.

---

## 4. Remaining Commands to Run (Once Daily Quota Resets / With `[eval]` Extras)

```bash
# Re-run v2 sharpened prompt on all 100 messages (after 200k TPD resets)
backend/.venv/bin/python eval/eval_classification.py --data eval/data/messages_test_100.jsonl --mode few_shot --model openai/gpt-oss-120b

# Zero-shot baseline
backend/.venv/bin/python eval/eval_classification.py --data eval/data/messages_test_100.jsonl --mode zero_shot --model openai/gpt-oss-120b

# Fine-tuned DeBERTa-v3-small baseline (requires `cd backend && uv pip install -e ".[eval]"`)
backend/.venv/bin/python eval/generate_synthetic.py --contracts 30 --out eval/data/messages_train.jsonl
backend/.venv/bin/python eval/train_deberta.py --train eval/data/messages_train.jsonl --test eval/data/messages_test_100.jsonl
```
