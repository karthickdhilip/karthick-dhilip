from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

GLOSSARY_PATH = Path("docs/business_glossary.md")
DEFAULT_DOCUMENTS = [
    "orders table: order_id, customer_id, order_date, status. Use it for order counts, date filters, and order status analytics.",
    "order_items table: order_item_id, order_id, product_id, quantity, unit_price, discount, line_amount. Use line_amount for revenue and order amount metrics.",
    "customers table: customer_id, customer_name, region, segment, signup_date. Use it for customer lookups, top customers, and region filters.",
    "products table: product_id, product_name, category, unit_price. Use it for category and product analytics.",
    "payments table: payment_id, order_id, payment_method, payment_status, amount. Use it for payment status and collected amount analytics.",
    "revenue and total order amount mean the sum of order_items.line_amount for non-cancelled orders.",
    "top customers by revenue means customers ranked by sum of order_items.line_amount.",
    "pending orders means orders where orders.status equals pending.",
]


@dataclass(frozen=True)
class RetrievedContext:
    text: str
    score: float
    source: str


def tokenize(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9_]+", text.lower()))


def load_documents() -> list[tuple[str, str]]:
    documents = [("default", document) for document in DEFAULT_DOCUMENTS]
    if GLOSSARY_PATH.exists():
        sections = [
            section.strip() for section in GLOSSARY_PATH.read_text(encoding="utf-8").split("\n\n")
        ]
        documents.extend(("docs/business_glossary.md", section) for section in sections if section)
    return documents


def retrieve_context(question: str, top_k: int = 3) -> list[RetrievedContext]:
    query_terms = tokenize(question)
    scored: list[RetrievedContext] = []
    for source, document in load_documents():
        document_terms = tokenize(document)
        overlap = query_terms & document_terms
        score = len(overlap) / max(len(query_terms), 1)
        if score > 0:
            scored.append(RetrievedContext(text=document, score=round(score, 4), source=source))
    scored.sort(key=lambda item: item.score, reverse=True)
    return scored[:top_k]


def context_as_text(question: str, top_k: int = 3) -> str:
    contexts = retrieve_context(question, top_k=top_k)
    return "\n".join(f"- {item.text}" for item in contexts)
