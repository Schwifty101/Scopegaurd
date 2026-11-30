"""Evaluate Stage 1 scope extraction field-level F1 (target >= 0.85)."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
load_dotenv(Path(__file__).resolve().parents[1] / ".env")

from pipeline import extract_scope_ledger


def _norm_set(items: list[str]) -> set[str]:
    return {s.strip().lower() for s in items if s.strip()}


def _f1(pred: set[str], gold: set[str]) -> float:
    if not pred and not gold:
        return 1.0
    if not pred or not gold:
        return 0.0
    # Match if either string is a substring of the other to avoid penalizing minor phrasing diffs.
    tp = sum(1 for p in pred if any(p in g or g in p for g in gold))
    prec = tp / len(pred)
    rec = tp / len(gold)
    return 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0


def evaluate(data_path: Path, model: str | None = None) -> None:
    rows = [json.loads(line) for line in data_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    scores = {"deliverables": [], "exclusions": [], "revision_rounds": [], "deadline": [], "price": []}

    for idx, row in enumerate(rows, 1):
        ledger, _ = extract_scope_ledger(row["contract_text"], model=model, log_to_db=False)
        gold = row["gold_ledger"]

        scores["deliverables"].append(_f1(_norm_set(ledger.deliverables), _norm_set(gold.get("deliverables", []))))
        scores["exclusions"].append(_f1(_norm_set(ledger.exclusions), _norm_set(gold.get("exclusions", []))))
        scores["revision_rounds"].append(1.0 if ledger.revision_rounds == gold.get("revision_rounds") else 0.0)
        scores["deadline"].append(
            1.0 if (ledger.deadline or "").lower() == (gold.get("deadline") or "").lower() else 0.0
        )
        scores["price"].append(1.0 if (ledger.price or "").lower() == (gold.get("price") or "").lower() else 0.0)
        print(f"[{idx}/{len(rows)}] deliverables F1={scores['deliverables'][-1]:.2f}")

    avg_by_field = {k: sum(v) / len(v) for k, v in scores.items() if v}
    overall = sum(avg_by_field.values()) / len(avg_by_field)
    print("\n--- Scope Extraction Results ---")
    for k, v in avg_by_field.items():
        print(f"  {k:16s}: {v:.3f}")
    print(f"  {'OVERALL F1':16s}: {overall:.3f}  (target >= 0.85)")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, default=Path("eval/data/contracts_sample.jsonl"))
    p.add_argument("--model", type=str, default=None)
    args = p.parse_args()
    evaluate(args.data, args.model)
