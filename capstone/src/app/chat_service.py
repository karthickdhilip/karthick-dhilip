from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

from src.app.response_formatter import format_response
from src.data.generate_synthetic_data import main as generate_data
from src.data.load_sqlite import load_database
from src.nlp.intent_parser import parse_intent
from src.query.query_builder import QueryPlan, build_query
from src.retrieval.schema_retriever import retrieve_context
from src.security.access_control import can_access, explain_denial

DB_PATH = Path("data/analytics.db")


def ensure_database() -> None:
    if not DB_PATH.exists():
        generate_data()
        load_database(DB_PATH)


def execute_query(plan: QueryPlan) -> list[dict[str, Any]]:
    ensure_database()
    with sqlite3.connect(DB_PATH) as connection:
        connection.row_factory = sqlite3.Row
        cursor = connection.execute(plan.sql, plan.params)
        return [dict(row) for row in cursor.fetchall()]


def apply_follow_up_context(
    question: str, parsed: dict[str, Any], conversation_context: dict[str, Any] | None
) -> dict[str, Any]:
    if not conversation_context:
        return parsed
    previous = conversation_context.get("last_parsed") or {}
    text = question.lower().strip()
    follow_up_markers = ["what about", "instead", "same", "last week", "yesterday", "today"]
    if parsed.get("intent") == "unsupported" and any(
        marker in text for marker in follow_up_markers
    ):
        merged = dict(previous)
        merged["date_range"] = parsed.get("date_range") or previous.get("date_range", "all_time")
        if parsed.get("limit"):
            merged["limit"] = parsed["limit"]
        return merged
    if "instead" in text and previous:
        merged = dict(previous)
        if parsed.get("limit"):
            merged["limit"] = parsed["limit"]
        if parsed.get("date_range") != "all_time":
            merged["date_range"] = parsed["date_range"]
        return merged
    return parsed


def answer_question(
    question: str,
    role: str = "analyst",
    model: str = "mistral",
    conversation_context: dict[str, Any] | None = None,
    use_llm: bool = True,
) -> dict[str, Any]:
    parsed = parse_intent(question, model=model, use_llm=use_llm)
    parsed = apply_follow_up_context(question, parsed, conversation_context)
    intent = parsed.get("intent")
    retrieved_context = retrieve_context(question)

    if intent == "unsupported":
        return {
            "answer": "I can help with read-only customer and order analytics questions, but this request is unsupported or unsafe.",
            "parsed": parsed,
            "rows": [],
            "sql": None,
            "params": {},
            "retrieved_context": retrieved_context,
        }

    if not can_access(role, intent):
        return {
            "answer": explain_denial(role, intent),
            "parsed": parsed,
            "rows": [],
            "sql": None,
            "params": {},
            "retrieved_context": retrieved_context,
        }

    try:
        plan = build_query(parsed)
        rows = execute_query(plan)
        answer = format_response(plan.intent, rows, plan.summary)
        return {
            "answer": answer,
            "parsed": parsed,
            "rows": rows,
            "sql": " ".join(plan.sql.split()),
            "params": plan.params,
            "retrieved_context": retrieved_context,
        }
    except Exception as exc:
        return {
            "answer": f"I could not complete that analytics request: {exc}",
            "parsed": parsed,
            "rows": [],
            "sql": None,
            "params": {},
            "retrieved_context": retrieved_context,
        }
