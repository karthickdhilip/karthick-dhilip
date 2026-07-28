from __future__ import annotations

import csv
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.retrieval.schema_retriever import retrieve_context

RESULTS_PATH = Path("evaluation/results/retrieval_eval.csv")
CASES = [
    {"question": "total order amount today", "expected": "line_amount"},
    {"question": "top customers by revenue", "expected": "top customers"},
    {"question": "orders by status", "expected": "status"},
    {"question": "revenue by region", "expected": "region"},
    {"question": "customer order history", "expected": "customers table"},
]


def reciprocal_rank(contexts: list[str], expected: str) -> float:
    expected_lower = expected.lower()
    for index, context in enumerate(contexts, start=1):
        if expected_lower in context.lower():
            return 1 / index
    return 0.0


def main() -> None:
    rows = []
    recall_at_1_hits = 0
    recall_at_3_hits = 0
    reciprocal_ranks = []
    for case in CASES:
        contexts = [item.text for item in retrieve_context(case["question"], top_k=3)]
        expected = case["expected"].lower()
        recall_at_1 = bool(contexts[:1] and expected in contexts[0].lower())
        recall_at_3 = any(expected in context.lower() for context in contexts)
        rr = reciprocal_rank(contexts, case["expected"])
        recall_at_1_hits += int(recall_at_1)
        recall_at_3_hits += int(recall_at_3)
        reciprocal_ranks.append(rr)
        rows.append(
            {
                "question": case["question"],
                "expected_context": case["expected"],
                "recall_at_1": int(recall_at_1),
                "recall_at_3": int(recall_at_3),
                "reciprocal_rank": round(rr, 4),
            }
        )

    total = len(CASES)
    rows.append(
        {
            "question": "SUMMARY",
            "expected_context": "",
            "recall_at_1": round(recall_at_1_hits / total, 4),
            "recall_at_3": round(recall_at_3_hits / total, 4),
            "reciprocal_rank": round(sum(reciprocal_ranks) / total, 4),
        }
    )

    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    with RESULTS_PATH.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote retrieval evaluation results to {RESULTS_PATH}")


if __name__ == "__main__":
    main()
