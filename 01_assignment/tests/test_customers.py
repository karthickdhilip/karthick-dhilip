"""Unit tests for the Customer CRUD API.

Uses FastAPI's ``TestClient`` (backed by ``httpx``) with a fresh in-memory
store for every test so tests are fully isolated.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.data.mock_store import CustomerStore
from app.main import app
from app.models.customer import CustomerResponse
from app.routers.customers import get_customer_service
from app.services.customer_service import CustomerService

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def isolated_store() -> CustomerStore:
    """Return a fresh, empty in-memory customer store for each test."""
    return {}


@pytest.fixture()
def client(isolated_store: CustomerStore) -> TestClient:
    """Return a ``TestClient`` wired to the isolated store via dependency override."""

    def override_service() -> CustomerService:
        """Provide a ``CustomerService`` backed by the isolated store."""
        return CustomerService(isolated_store)

    app.dependency_overrides[get_customer_service] = override_service
    yield TestClient(app)
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

VALID_PAYLOAD: dict = {
    "firstname": "Jane",
    "lastname": "Doe",
    "email": "jane.doe@example.com",
    "phone": "+1-555-9999",
    "address": "1 Test Lane",
    "city": "Testville",
    "state": "TX",
    "zip_code": "75001",
}


def _create_customer(client: TestClient, payload: dict | None = None) -> dict:
    """Helper that creates a customer and returns the response JSON."""
    response = client.post("/customers/", json=payload or VALID_PAYLOAD)
    assert response.status_code == 201
    return response.json()


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------


def test_health_check(client: TestClient) -> None:
    """GET /health should return 200 with status ok."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


# ---------------------------------------------------------------------------
# Create (POST /customers/)
# ---------------------------------------------------------------------------


def test_create_customer_success(client: TestClient) -> None:
    """Creating a customer with all valid fields should return 201 and the new record."""
    response = client.post("/customers/", json=VALID_PAYLOAD)
    assert response.status_code == 201
    data = response.json()
    assert data["firstname"] == VALID_PAYLOAD["firstname"]
    assert data["email"] == VALID_PAYLOAD["email"]
    assert data["phone"] == VALID_PAYLOAD["phone"]
    assert "id" in data


def test_create_customer_minimal(client: TestClient) -> None:
    """Creating a customer with only mandatory fields should succeed."""
    payload = {
        "firstname": "Min",
        "email": "min@example.com",
        "phone": "1234567890",
    }
    response = client.post("/customers/", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["lastname"] is None
    assert data["address"] is None


def test_create_customer_missing_firstname(client: TestClient) -> None:
    """Omitting the mandatory firstname field should return 422."""
    payload = {k: v for k, v in VALID_PAYLOAD.items() if k != "firstname"}
    response = client.post("/customers/", json=payload)
    assert response.status_code == 422


def test_create_customer_missing_email(client: TestClient) -> None:
    """Omitting the mandatory email field should return 422."""
    payload = {k: v for k, v in VALID_PAYLOAD.items() if k != "email"}
    response = client.post("/customers/", json=payload)
    assert response.status_code == 422


def test_create_customer_missing_phone(client: TestClient) -> None:
    """Omitting the mandatory phone field should return 422."""
    payload = {k: v for k, v in VALID_PAYLOAD.items() if k != "phone"}
    response = client.post("/customers/", json=payload)
    assert response.status_code == 422


def test_create_customer_invalid_email(client: TestClient) -> None:
    """Supplying a malformed email should return 422."""
    payload = {**VALID_PAYLOAD, "email": "not-an-email"}
    response = client.post("/customers/", json=payload)
    assert response.status_code == 422


def test_create_customer_blank_firstname(client: TestClient) -> None:
    """A blank firstname (spaces only) should return 422."""
    payload = {**VALID_PAYLOAD, "firstname": "   "}
    response = client.post("/customers/", json=payload)
    assert response.status_code == 422


def test_create_customer_invalid_phone(client: TestClient) -> None:
    """A phone containing illegal characters should return 422."""
    payload = {**VALID_PAYLOAD, "phone": "abc-PHONE"}
    response = client.post("/customers/", json=payload)
    assert response.status_code == 422


# ---------------------------------------------------------------------------
# Read all (GET /customers/)
# ---------------------------------------------------------------------------


def test_list_customers_empty(client: TestClient) -> None:
    """Listing customers on an empty store should return an empty list."""
    response = client.get("/customers/")
    assert response.status_code == 200
    assert response.json() == []


def test_list_customers_returns_all(client: TestClient) -> None:
    """All created customers should appear in the list response."""
    _create_customer(client)
    _create_customer(client, {**VALID_PAYLOAD, "email": "other@example.com"})
    response = client.get("/customers/")
    assert response.status_code == 200
    assert len(response.json()) == 2


# ---------------------------------------------------------------------------
# Read single (GET /customers/{id})
# ---------------------------------------------------------------------------


def test_get_customer_success(client: TestClient) -> None:
    """Fetching an existing customer by ID should return the record."""
    created = _create_customer(client)
    response = client.get(f"/customers/{created['id']}")
    assert response.status_code == 200
    assert response.json()["id"] == created["id"]


def test_get_customer_not_found(client: TestClient) -> None:
    """Fetching a non-existent customer ID should return 404."""
    response = client.get("/customers/non-existent-id")
    assert response.status_code == 404


# ---------------------------------------------------------------------------
# Update (PUT /customers/{id})
# ---------------------------------------------------------------------------


def test_update_customer_success(client: TestClient) -> None:
    """Updating an existing customer with valid data should return the updated record."""
    created = _create_customer(client)
    updated_payload = {**VALID_PAYLOAD, "firstname": "Updated", "city": "NewCity"}
    response = client.put(f"/customers/{created['id']}", json=updated_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["firstname"] == "Updated"
    assert data["city"] == "NewCity"
    assert data["id"] == created["id"]


def test_update_customer_not_found(client: TestClient) -> None:
    """Updating a non-existent customer should return 404."""
    response = client.put("/customers/ghost-id", json=VALID_PAYLOAD)
    assert response.status_code == 404


def test_update_customer_missing_mandatory_field(client: TestClient) -> None:
    """Updating a customer without a mandatory field should return 422."""
    created = _create_customer(client)
    payload = {k: v for k, v in VALID_PAYLOAD.items() if k != "email"}
    response = client.put(f"/customers/{created['id']}", json=payload)
    assert response.status_code == 422


# ---------------------------------------------------------------------------
# Delete (DELETE /customers/{id})
# ---------------------------------------------------------------------------


def test_delete_customer_success(client: TestClient) -> None:
    """Deleting an existing customer should return 204 No Content."""
    created = _create_customer(client)
    response = client.delete(f"/customers/{created['id']}")
    assert response.status_code == 204


def test_delete_customer_removes_record(client: TestClient) -> None:
    """After deletion, fetching the same customer should return 404."""
    created = _create_customer(client)
    client.delete(f"/customers/{created['id']}")
    response = client.get(f"/customers/{created['id']}")
    assert response.status_code == 404


def test_delete_customer_not_found(client: TestClient) -> None:
    """Deleting a non-existent customer should return 404."""
    response = client.delete("/customers/ghost-id")
    assert response.status_code == 404
