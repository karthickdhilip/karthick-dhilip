"""In-memory mock data store for customers.

Provides a thread-safe dictionary-based store pre-populated with sample data.
"""

from __future__ import annotations

import logging
from typing import MutableMapping
from uuid import uuid4

from app.models.customer import CustomerResponse

logger = logging.getLogger(__name__)

# Type alias for the store
CustomerStore = MutableMapping[str, CustomerResponse]

# ---------------------------------------------------------------------------
# Pre-populated mock data
# ---------------------------------------------------------------------------
_INITIAL_CUSTOMERS: list[dict] = [
    {
        "id": "a1b2c3d4-0001-0001-0001-000000000001",
        "firstname": "Alice",
        "lastname": "Smith",
        "email": "alice.smith@example.com",
        "phone": "+1-555-0101",
        "address": "100 Maple Street",
        "city": "Springfield",
        "state": "IL",
        "zip_code": "62701",
    },
    {
        "id": "a1b2c3d4-0002-0002-0002-000000000002",
        "firstname": "Bob",
        "lastname": "Johnson",
        "email": "bob.johnson@example.com",
        "phone": "+1-555-0202",
        "address": "200 Oak Avenue",
        "city": "Shelbyville",
        "state": "IL",
        "zip_code": "62565",
    },
    {
        "id": "a1b2c3d4-0003-0003-0003-000000000003",
        "firstname": "Carol",
        "lastname": None,
        "email": "carol@example.com",
        "phone": "+1-555-0303",
        "address": None,
        "city": "Capital City",
        "state": "IL",
        "zip_code": None,
    },
]


def _build_initial_store() -> CustomerStore:
    """Build and return the initial in-memory store from mock data."""
    store: CustomerStore = {}
    for raw in _INITIAL_CUSTOMERS:
        customer = CustomerResponse(**raw)
        store[customer.id] = customer
        logger.debug("Loaded mock customer id=%s", customer.id)
    return store


# Module-level singleton store
customer_store: CustomerStore = _build_initial_store()


def generate_id() -> str:
    """Generate a new unique customer ID (UUID4)."""
    return str(uuid4())
