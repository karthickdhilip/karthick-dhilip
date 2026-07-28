from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from typing import Any

SUPPORTED_INTENTS = {
    "total_order_amount",
    "order_count",
    "top_customers_by_revenue",
    "orders_by_status",
    "customer_order_history",
    "revenue_by_region",
    "revenue_trend",
}


@dataclass(frozen=True)
class QueryPlan:
    intent: str
    sql: str
    params: dict[str, Any]
    summary: str


def resolve_date_range(date_range: str | None) -> tuple[str | None, str | None, str]:
    today = date.today()
    value = (date_range or "all_time").strip().lower()
    if value == "today":
        return today.isoformat(), today.isoformat(), "today"
    if value == "yesterday":
        yesterday = today - timedelta(days=1)
        return yesterday.isoformat(), yesterday.isoformat(), "yesterday"
    if value in {"last_7_days", "last week", "last_week"}:
        start = today - timedelta(days=7)
        return start.isoformat(), today.isoformat(), "the last 7 days"
    if value in {"this_month", "this month"}:
        start = today.replace(day=1)
        return start.isoformat(), today.isoformat(), "this month"
    if value in {"last_30_days", "last 30 days"}:
        start = today - timedelta(days=30)
        return start.isoformat(), today.isoformat(), "the last 30 days"
    return None, None, "all time"


def date_filter(start_date: str | None, end_date: str | None) -> str:
    if start_date and end_date:
        return " AND o.order_date BETWEEN :start_date AND :end_date"
    return ""


def with_date_params(
    params: dict[str, Any], start_date: str | None, end_date: str | None
) -> dict[str, Any]:
    if start_date and end_date:
        params["start_date"] = start_date
        params["end_date"] = end_date
    return params


def build_query(parsed: dict[str, Any]) -> QueryPlan:
    intent = str(parsed.get("intent") or "unsupported")
    if intent not in SUPPORTED_INTENTS:
        raise ValueError(f"Unsupported intent: {intent}")

    start_date, end_date, label = resolve_date_range(parsed.get("date_range"))
    params: dict[str, Any] = with_date_params({}, start_date, end_date)
    where_date = date_filter(start_date, end_date)
    filters = parsed.get("filters") or {}
    limit = int(parsed.get("limit") or 5)
    limit = max(1, min(limit, 25))

    if intent == "total_order_amount":
        sql = f"""
            SELECT COALESCE(SUM(oi.line_amount), 0) AS total_order_amount
            FROM orders o
            JOIN order_items oi ON oi.order_id = o.order_id
            WHERE o.status != 'cancelled'{where_date}
        """
        return QueryPlan(intent, sql, params, f"Total order amount for {label}")

    if intent == "order_count":
        sql = f"""
            SELECT COUNT(*) AS order_count
            FROM orders o
            WHERE 1 = 1{where_date}
        """
        return QueryPlan(intent, sql, params, f"Order count for {label}")

    if intent == "top_customers_by_revenue":
        params["limit"] = limit
        sql = f"""
            SELECT c.customer_name, c.region, ROUND(SUM(oi.line_amount), 2) AS revenue
            FROM orders o
            JOIN customers c ON c.customer_id = o.customer_id
            JOIN order_items oi ON oi.order_id = o.order_id
            WHERE o.status != 'cancelled'{where_date}
            GROUP BY c.customer_id, c.customer_name, c.region
            ORDER BY revenue DESC
            LIMIT :limit
        """
        return QueryPlan(intent, sql, params, f"Top {limit} customers by revenue for {label}")

    if intent == "orders_by_status":
        sql = f"""
            SELECT o.status, COUNT(*) AS order_count
            FROM orders o
            WHERE 1 = 1{where_date}
            GROUP BY o.status
            ORDER BY order_count DESC
        """
        return QueryPlan(intent, sql, params, f"Orders by status for {label}")

    if intent == "customer_order_history":
        customer_name = str(
            filters.get("customer_name") or parsed.get("customer_name") or ""
        ).strip()
        if not customer_name:
            raise ValueError("customer_order_history requires customer_name")
        params["customer_name"] = f"%{customer_name}%"
        params["limit"] = limit
        sql = f"""
            SELECT c.customer_name, o.order_id, o.order_date, o.status,
                   ROUND(SUM(oi.line_amount), 2) AS order_amount
            FROM orders o
            JOIN customers c ON c.customer_id = o.customer_id
            JOIN order_items oi ON oi.order_id = o.order_id
            WHERE c.customer_name LIKE :customer_name{where_date}
            GROUP BY c.customer_name, o.order_id, o.order_date, o.status
            ORDER BY o.order_date DESC
            LIMIT :limit
        """
        return QueryPlan(
            intent, sql, params, f"Recent orders for customers matching '{customer_name}'"
        )

    if intent == "revenue_by_region":
        sql = f"""
            SELECT c.region, ROUND(SUM(oi.line_amount), 2) AS revenue
            FROM orders o
            JOIN customers c ON c.customer_id = o.customer_id
            JOIN order_items oi ON oi.order_id = o.order_id
            WHERE o.status != 'cancelled'{where_date}
            GROUP BY c.region
            ORDER BY revenue DESC
        """
        return QueryPlan(intent, sql, params, f"Revenue by region for {label}")

    if intent == "revenue_trend":
        sql = f"""
            SELECT substr(o.order_date, 1, 7) AS month, ROUND(SUM(oi.line_amount), 2) AS revenue
            FROM orders o
            JOIN order_items oi ON oi.order_id = o.order_id
            WHERE o.status != 'cancelled'{where_date}
            GROUP BY substr(o.order_date, 1, 7)
            ORDER BY month
        """
        return QueryPlan(intent, sql, params, f"Monthly revenue trend for {label}")

    raise ValueError(f"No query template for intent: {intent}")
