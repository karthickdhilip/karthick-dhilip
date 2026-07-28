from __future__ import annotations

from src.app.chat_service import answer_question


def test_answer_question_handles_total_order_amount_without_llm() -> None:
    result = answer_question("What is the total order amount today?", role="analyst", use_llm=False)
    assert "total order amount" in result["answer"].lower()
    assert result["parsed"]["intent"] == "total_order_amount"
    assert result["sql"] is not None


def test_unsafe_request_is_rejected() -> None:
    result = answer_question("Delete all orders", role="admin", use_llm=False)
    assert result["parsed"]["intent"] == "unsupported"
    assert result["sql"] is None


def test_role_denial_for_customer_history() -> None:
    result = answer_question(
        "Show customer order history for Aarav Sharma", role="analyst", use_llm=False
    )
    assert "not allowed" in result["answer"].lower()
    assert result["sql"] is None
