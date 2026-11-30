"""Evaluate Stage 4 effort estimation error against logged hours (target within 30%)."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
load_dotenv(Path(__file__).resolve().parents[1] / ".env")

from pipeline import estimate_effort


def evaluate(data_path: Path, hourly_rate: float = 25.0, model: str | None = None) -> None:
    rows = [json.loads(line) for line in data_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    pct_errors = []

    for idx, row in enumerate(rows, 1):
        est, _ = estimate_effort(
            message_redacted=row["request"],
            similar_tasks=row.get("similar_tasks", []),
            hourly_rate=hourly_rate,
            model=model,
            log_to_db=False,
        )
        mid = (est.hours_min + est.hours_max) / 2.0
        actual = float(row["actual_hours"])
        err = abs(mid - actual) / actual
        pct_errors.append(err)
        print(f"[{idx}/{len(rows)}] pred={mid:.1f}h actual={actual:.1f}h err={err:.1%}")

    mean_err = sum(pct_errors) / len(pct_errors) if pct_errors else 0.0
    print(f"\nMean Absolute Percentage Error: {mean_err:.1%}  (target <= 30%)")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--data", type=Path, default=Path("eval/data/tasks_sample.jsonl"))
    p.add_argument("--model", type=str, default=None)
    args = p.parse_args()
    evaluate(args.data, model=args.model)
