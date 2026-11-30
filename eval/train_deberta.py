"""Fine-tune and evaluate a small DeBERTa-v3-small baseline on the ScopeGuard classification dataset."""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

LABELS = ["in_scope", "ambiguous", "out_of_scope"]
L2I = {l: i for i, l in enumerate(LABELS)}


def _load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _format_input(row: dict) -> str:
    clauses = " | ".join(f"{c['clause_ref']}: {c['text']}" for c in row["clauses"])
    return f"Message: {row['message']} [SEP] Scope: {clauses}"


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--train", type=Path, default=Path("eval/data/messages_train.jsonl"))
    p.add_argument("--test", type=Path, default=Path("eval/data/messages_test_sample.jsonl"))
    p.add_argument("--model", type=str, default="microsoft/deberta-v3-small")
    p.add_argument("--epochs", type=int, default=4)
    p.add_argument("--out", type=Path, default=Path("eval/outputs/deberta"))
    args = p.parse_args()

    from datasets import Dataset
    from sklearn.metrics import f1_score
    from transformers import AutoModelForSequenceClassification, AutoTokenizer, Trainer, TrainingArguments

    train_rows = _load_jsonl(args.train)
    test_rows = _load_jsonl(args.test)

    tokenizer = AutoTokenizer.from_pretrained(args.model)

    def _to_ds(rows):
        ds = Dataset.from_list([{"text": _format_input(r), "label": L2I[r["label"]]} for r in rows])
        return ds.map(lambda b: tokenizer(b["text"], truncation=True, max_length=384, padding="max_length"), batched=True)

    train_ds = _to_ds(train_rows)
    test_ds = _to_ds(test_rows)

    model = AutoModelForSequenceClassification.from_pretrained(args.model, num_labels=len(LABELS))
    trainer = Trainer(
        model=model,
        args=TrainingArguments(
            output_dir=str(args.out),
            num_train_epochs=args.epochs,
            per_device_train_batch_size=8,
            per_device_eval_batch_size=16,
            learning_rate=3e-5,
            logging_steps=10,
            save_strategy="no",
        ),
        train_dataset=train_ds,
    )
    trainer.train()

    t0 = time.perf_counter()
    preds = trainer.predict(test_ds).predictions.argmax(axis=-1)
    avg_ms = (time.perf_counter() - t0) * 1000 / len(test_rows)
    y_true = [L2I[r["label"]] for r in test_rows]
    macro_f1 = f1_score(y_true, preds, average="macro")
    print(f"\nDeBERTa-v3-small Macro-F1: {macro_f1:.3f} | Avg latency: {avg_ms:.1f} ms/msg")


if __name__ == "__main__":
    main()
