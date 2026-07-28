from __future__ import annotations

from src.security.access_control import can_access, normalize_role


def test_analyst_can_access_aggregate_metrics() -> None:
    assert can_access("analyst", "total_order_amount")
    assert can_access("analyst", "orders_by_status")


def test_analyst_cannot_access_customer_history() -> None:
    assert not can_access("analyst", "customer_order_history")


def test_unknown_role_defaults_to_analyst() -> None:
    assert normalize_role("unknown") == "analyst"
