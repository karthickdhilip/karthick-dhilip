from __future__ import annotations

from typing import Any


def currency(value: Any) -> str:
    return f"${float(value):,.2f}"


def format_table(rows: list[dict[str, Any]]) -> str:
    if not rows:
        return "No matching records were found."
    headers = list(rows[0].keys())
    lines = [" | ".join(headers), " | ".join(["---"] * len(headers))]
    for row in rows:
        lines.append(" | ".join(str(row.get(header, "")) for header in headers))
    return "\n".join(lines)


def format_response(intent: str, rows: list[dict[str, Any]], summary: str) -> str:
    if not rows:
        return f"{summary}: no matching data found."

    first = rows[0]
    if intent == "total_order_amount":
        return f"{summary} is {currency(first['total_order_amount'])}."
    if intent == "order_count":
        return f"{summary} is {int(first['order_count']):,}."
    if intent == "top_customers_by_revenue":
        leaders = [
            f"{index}. {row['customer_name']} ({row['region']}) - {currency(row['revenue'])}"
            for index, row in enumerate(rows, start=1)
        ]
        return summary + ":\n" + "\n".join(leaders)
    if intent == "orders_by_status":
        return (
            summary
            + ":\n"
            + "\n".join(f"- {row['status']}: {int(row['order_count']):,}" for row in rows)
        )
    if intent == "customer_order_history":
        return summary + ":\n" + format_table(rows)
    if intent == "revenue_by_region":
        return (
            summary
            + ":\n"
            + "\n".join(f"- {row['region']}: {currency(row['revenue'])}" for row in rows)
        )
    if intent == "revenue_trend":
        return (
            summary
            + ":\n"
            + "\n".join(f"- {row['month']}: {currency(row['revenue'])}" for row in rows)
        )
    return summary + ":\n" + format_table(rows)
