from __future__ import annotations

import csv
import json
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.app.chat_service import answer_question, ensure_database

QUESTIONS_PATH = Path("evaluation/sample_questions.json")
RESULTS_PATH = Path("evaluation/results/model_comparison.csv")
MODELS = ["mistral", "phi3:mini"]
MODEL_METADATA = {
    "mistral": {"size": "7B", "use_case_fit": 4},
    "phi3:mini": {"size": "3.8B", "use_case_fit": 3},
}


def is_ollama_model_available(model: str) -> bool:
    try:
        import ollama

        ollama.show(model)
        return True
    except Exception:
        return False


def load_questions() -> list[dict[str, str]]:
    return json.loads(QUESTIONS_PATH.read_text(encoding="utf-8"))


def evaluate_model(model: str, questions: list[dict[str, str]]) -> dict[str, object]:
    llm_available = is_ollama_model_available(model)
    correct_intents = 0
    answered = 0
    latencies: list[float] = []
    for item in questions:
        start = time.perf_counter()
        result = answer_question(
            item["question"], role=item.get("role", "analyst"), model=model, use_llm=True
        )
        latencies.append(time.perf_counter() - start)
        if result["parsed"].get("intent") == item["expected_intent"]:
            correct_intents += 1
        if result["answer"] and "could not complete" not in result["answer"].lower():
            answered += 1

    total = len(questions)
    avg_latency = sum(latencies) / max(total, 1)
    metadata = MODEL_METADATA.get(model, {"size": "unknown", "use_case_fit": 3})
    return {
        "model": model,
        "llm_runtime_available": llm_available,
        "evaluation_mode": "ollama" if llm_available else "heuristic_fallback",
        "intent_accuracy": round(correct_intents / total, 4),
        "answer_completion_rate": round(answered / total, 4),
        "average_latency_seconds": round(avg_latency, 4),
        "size": metadata["size"],
        "use_case_fit_score_1_to_5": metadata["use_case_fit"],
    }


def main() -> None:
    ensure_database()
    questions = load_questions()
    rows = [evaluate_model(model, questions) for model in MODELS]
    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    with RESULTS_PATH.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote model comparison results to {RESULTS_PATH}")
    if any(not row["llm_runtime_available"] for row in rows):
        print(
            "Warning: at least one model was not available through Ollama. "
            "Rerun inside the devcontainer after `ollama serve` and `ollama pull` for final benchmark numbers."
        )
    for row in rows:
        print(row)


if __name__ == "__main__":
    main()
