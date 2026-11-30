"""Evaluate Stage 3 classification, ablations (-retrieval, -verifier), citation validity, cost & latency."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
load_dotenv(Path(__file__).resolve().parents[1] / ".env")

from llm import embed_texts
from pipeline import classify_request, verify_citation

LABELS = ["in_scope", "ambiguous", "out_of_scope"]


def _macro_f1(y_true: list[str], y_pred: list[str]) -> float:
    f1s = []
    for lbl in LABELS:
        tp = sum(1 for t, p in zip(y_true, y_pred) if t == lbl and p == lbl)
        fp = sum(1 for t, p in zip(y_true, y_pred) if t != lbl and p == lbl)
        fn = sum(1 for t, p in zip(y_true, y_pred) if t == lbl and p != lbl)
        prec = tp / (tp + fp) if (tp + fp) else 0.0
        rec = tp / (tp + fn) if (tp + fn) else 0.0
        f1s.append(2 * prec * rec / (prec + rec) if (prec + rec) else 0.0)
    return sum(f1s) / len(f1s)


def _cosine(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def _top_clauses(query: str, clauses: list[dict], k: int = 4) -> list[dict]:
    if len(clauses) <= k:
        return clauses
    vecs = embed_texts([query] + [c["text"] for c in clauses])
    q_vec, c_vecs = vecs[0], vecs[1:]
    scored = sorted(zip(clauses, c_vecs), key=lambda pair: _cosine(q_vec, pair[1]), reverse=True)
    return [c for c, _ in scored[:k]]


def evaluate(
    data_path: Path,
    mode: str,
    use_retrieval: bool,
    use_verifier: bool,
    model: str | None = None,
) -> None:
    rows = [json.loads(line) for line in data_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    few_shot = mode == "few_shot"

    y_true, y_pred_raw, y_pred_verified = [], [], []
    valid_citations = 0
    total_cost = 0.0
    total_ms = 0

    for idx, row in enumerate(rows, 1):
        clauses = row["clauses"]
        retrieved = _top_clauses(row["message"], clauses, k=4) if use_retrieval else []

        cls, metrics = classify_request(
            message_redacted=row["message"],
            retrieved_clauses=retrieved,
            few_shot=few_shot,
            model=model,
            log_to_db=False,
        )
        ok, _ = verify_citation(cls.cited_clause_ref, cls.cited_quote, clauses)
        if ok:
            valid_citations += 1

        raw_pred = cls.verdict
        ver_pred = cls.verdict if ok else "ambiguous"

        y_true.append(row["label"])
        y_pred_raw.append(raw_pred)
        y_pred_verified.append(ver_pred)
        total_cost += float(metrics["cost_usd"])
        total_ms += int(metrics["latency_ms"])
        if idx % 10 == 0 or idx == len(rows):
            print(f"[{idx}/{len(rows)}] gold={row['label']:12s} raw={raw_pred:12s} ver={ver_pred:12s} verified={ok}", flush=True)

    f1_ver = _macro_f1(y_true, y_pred_verified)
    f1_raw = _macro_f1(y_true, y_pred_raw)
    cite_rate = valid_citations / len(rows) if rows else 0.0
    avg_ms = total_ms / len(rows) if rows else 0.0
    cost_per_1k = (total_cost / len(rows)) * 1000 if rows else 0.0

    print(f"\n--- Classification Eval ({mode}, model={model or 'default'}, retrieval={use_retrieval}) ---")
    print(f"  Macro-F1 (+verifier): {f1_ver:.3f}  (target >= 0.80)")
    print(f"  Macro-F1 (-verifier): {f1_raw:.3f}")
    print(f"  Citation Validity   : {cite_rate:.1%}  (target >= 95%)")
    print(f"  Avg Latency         : {avg_ms:.0f} ms")
    print(f"  Est Cost / 1k msgs  : ${cost_per_1k:.4f}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, default=Path("eval/data/messages_test_sample.jsonl"))
    p.add_argument("--mode", choices=["few_shot", "zero_shot"], default="few_shot")
    p.add_argument("--no-retrieval", action="store_true")
    p.add_argument("--no-verifier", action="store_true")
    p.add_argument("--model", type=str, default=None)
    args = p.parse_args()
    evaluate(args.data, args.mode, not args.no_retrieval, not args.no_verifier, args.model)
