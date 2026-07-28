from __future__ import annotations

ROLE_PERMISSIONS = {
    "analyst": {
        "total_order_amount",
        "order_count",
        "orders_by_status",
        "revenue_by_region",
        "revenue_trend",
    },
    "manager": {
        "total_order_amount",
        "order_count",
        "orders_by_status",
        "revenue_by_region",
        "revenue_trend",
        "top_customers_by_revenue",
        "customer_order_history",
    },
    "admin": {
        "total_order_amount",
        "order_count",
        "orders_by_status",
        "revenue_by_region",
        "revenue_trend",
        "top_customers_by_revenue",
        "customer_order_history",
    },
}


def normalize_role(role: str | None) -> str:
    candidate = (role or "analyst").strip().lower()
    return candidate if candidate in ROLE_PERMISSIONS else "analyst"


def can_access(role: str | None, intent: str | None) -> bool:
    if not intent:
        return False
    normalized_role = normalize_role(role)
    return intent in ROLE_PERMISSIONS[normalized_role]


def explain_denial(role: str | None, intent: str | None) -> str:
    normalized_role = normalize_role(role)
    return (
        f"The {normalized_role} role is not allowed to run '{intent}'. "
        "Try an aggregate analytics question or switch to a role with broader access."
    )
