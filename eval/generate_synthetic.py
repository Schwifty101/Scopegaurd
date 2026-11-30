"""Generate synthetic freelance contracts and client message threads for train/dev splits."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
load_dotenv(Path(__file__).resolve().parents[1] / ".env")

from llm import call_json_llm


class SyntheticMessage(BaseModel):
    message: str
    label: str  # in_scope | ambiguous | out_of_scope
    relevant_clause_ref: str | None = None


class SyntheticBundle(BaseModel):
    contract_title: str
    contract_text: str
    clauses: list[dict[str, str]]
    messages: list[SyntheticMessage]


def generate_batch(n_contracts: int, out_path: Path, model: str | None = None) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    domains = [
        "Webflow marketing website",
        "React/Node SaaS MVP",
        "Brand identity & logo design",
        "SEO & blog content retainer",
        "Shopify storefront setup",
        "Mobile UI/UX Figma design",
    ]
    rows = []
    for i in range(n_contracts):
        domain = domains[i % len(domains)]
        bundle, _ = call_json_llm(
            stage="eval_synth",
            system_prompt=(
                "Generate a realistic short freelance contract (4-6 atomic clauses C1..C6 covering deliverables, "
                "exclusions, revisions, deadline, price) and 6 realistic informal client messages "
                "(2 in_scope, 2 ambiguous, 2 out_of_scope) for that contract."
            ),
            user_prompt=f"Domain: {domain}. Variation #{i + 1}. Keep messages natural and concise.",
            response_model=SyntheticBundle,
            model=model,
            temperature=0.7,
            log_to_db=False,
        )
        for m in bundle.messages:
            rows.append(
                {
                    "contract_title": bundle.contract_title,
                    "clauses": bundle.clauses,
                    "message": m.message,
                    "label": m.label,
                    "relevant_clause_ref": m.relevant_clause_ref,
                }
            )
        print(f"[{i + 1}/{n_contracts}] Generated {len(bundle.messages)} messages for '{bundle.contract_title}'")

    with out_path.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"Wrote {len(rows)} messages to {out_path}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--contracts", type=int, default=10)
    p.add_argument("--out", type=Path, default=Path("eval/data/messages_train.jsonl"))
    p.add_argument("--model", type=str, default=None)
    args = p.parse_args()
    generate_batch(args.contracts, args.out, args.model)
