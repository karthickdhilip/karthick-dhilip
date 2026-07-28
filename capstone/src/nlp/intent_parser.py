from __future__ import annotations

import json
import re
from typing import Any

from src.llm.ollama_client import chat
from src.retrieval.schema_retriever import context_as_text

INTENTS = [
    "total_order_amount",
    "order_count",
    "top_customers_by_revenue",
    "orders_by_status",
    "customer_order_history",
    "revenue_by_region",
    "revenue_trend",
    "unsupported",
]

UNSAFE_TERMS = {
    "delete",
    "drop",
    "truncate",
    "insert",
    "update",
    "alter",
    "password",
    "secret",
    "token",
}


def detect_date_range(question: str) -> str:
    text = question.lower()
    if "yesterday" in text:
        return "yesterday"
    if "today" in text:
        return "today"
    if "last week" in text or "last 7" in text:
        return "last_7_days"
    if "last 30" in text:
        return "last_30_days"
    if "this month" in text or "current month" in text:
        return "this_month"
    return "all_time"


def detect_limit(question: str) -> int | None:
    match = re.search(r"\btop\s+(\d+)\b|\b(\d+)\s+(?:customers|orders|regions)\b", question.lower())
    if not match:
        return None
    value = next(group for group in match.groups() if group)
    return max(1, min(int(value), 25))


def extract_customer_name(question: str) -> str | None:
    patterns = [
        r"customer\s+named\s+([a-zA-Z ]+)",
        r"customer\s+([a-zA-Z]+\s+[a-zA-Z]+)",
        r"for\s+([a-zA-Z]+\s+[a-zA-Z]+)",
    ]
    for pattern in patterns:
        match = re.search(pattern, question, flags=re.IGNORECASE)
        if match:
            return match.group(1).strip()
    return None


def heuristic_parse(question: str) -> dict[str, Any]:
    text = question.lower()
    if any(term in text for term in UNSAFE_TERMS):
        return {"intent": "unsupported", "reason": "unsafe_or_non_read_only_request"}

    parsed: dict[str, Any] = {
        "intent": "unsupported",
        "metric": None,
        "date_range": detect_date_range(question),
        "filters": {},
        "group_by": None,
        "limit": detect_limit(question),
    }

    if (
        "top" in text
        and "customer" in text
        and any(word in text for word in ["revenue", "amount", "sales"])
    ):
        parsed["intent"] = "top_customers_by_revenue"
        parsed["metric"] = "revenue"
        parsed["limit"] = parsed["limit"] or 5
    elif "region" in text and any(word in text for word in ["revenue", "amount", "sales"]):
        parsed["intent"] = "revenue_by_region"
        parsed["metric"] = "revenue"
        parsed["group_by"] = "region"
    elif "trend" in text or "monthly" in text or "month wise" in text:
        parsed["intent"] = "revenue_trend"
        parsed["metric"] = "revenue"
        parsed["group_by"] = "month"
    elif "status" in text or "pending" in text or "completed" in text or "shipped" in text:
        parsed["intent"] = "orders_by_status"
        parsed["metric"] = "order_count"
    elif "customer" in text and any(word in text for word in ["history", "orders", "details"]):
        parsed["intent"] = "customer_order_history"
        parsed["metric"] = "orders"
        customer_name = extract_customer_name(question)
        if customer_name:
            parsed["filters"] = {"customer_name": customer_name}
    elif any(
        phrase in text
        for phrase in ["how many orders", "order count", "orders were created", "number of orders"]
    ):
        parsed["intent"] = "order_count"
        parsed["metric"] = "orders"
    elif any(word in text for word in ["amount", "revenue", "sales"]):
        parsed["intent"] = "total_order_amount"
        parsed["metric"] = "revenue"

    return parsed


def build_prompt(question: str) -> str:
    context = context_as_text(question)
    return f"""
You classify business analytics questions for a customer/order SQLite database.
Return only compact JSON. Do not include explanations.

Allowed intents: {", ".join(INTENTS)}.
Allowed date_range values: today, yesterday, last_7_days, last_30_days, this_month, all_time.

Schema and metric context:
{context}

Question: {question}

JSON shape:
{{
  "intent": "...",
  "metric": "...",
  "date_range": "...",
  "filters": {{}},
  "group_by": null,
  "limit": null
}}
""".strip()


def parse_llm_json(content: str) -> dict[str, Any] | None:
    if not content:
        return None
    match = re.search(r"\{.*\}", content, flags=re.DOTALL)
    if not match:
        return None
    try:
        parsed = json.loads(match.group(0))
    except json.JSONDecodeError:
        return None
    if parsed.get("intent") in INTENTS:
        return parsed
    return None


def parse_intent(question: str, model: str = "mistral", use_llm: bool = True) -> dict[str, Any]:
    heuristic = heuristic_parse(question)
    if not use_llm or heuristic["intent"] == "unsupported":
        return heuristic

    response = chat(build_prompt(question), model=model, temperature=0.0)
    llm_parsed = parse_llm_json(response.content) if response.available else None
    if not llm_parsed:
        return heuristic

    for key, value in heuristic.items():
        if key not in llm_parsed or llm_parsed[key] in (None, "", {}, []):
            llm_parsed[key] = value
    if llm_parsed.get("intent") not in INTENTS:
        return heuristic
    return llm_parsed
