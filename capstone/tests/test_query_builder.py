from __future__ import annotations

from src.query.query_builder import build_query, resolve_date_range


def test_total_order_amount_query_contains_safe_template() -> None:
    plan = build_query({"intent": "total_order_amount", "date_range": "today"})
    assert plan.intent == "total_order_amount"
    assert "SELECT" in plan.sql
    assert "DROP" not in plan.sql.upper()
    assert "start_date" in plan.params


def test_top_customers_limit_is_capped() -> None:
    plan = build_query({"intent": "top_customers_by_revenue", "limit": 100})
    assert plan.params["limit"] == 25


def test_date_range_yesterday_has_same_start_and_end() -> None:
    start, end, label = resolve_date_range("yesterday")
    assert start == end
    assert label == "yesterday"
