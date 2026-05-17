"""FastAPI router for the /customers endpoints.

Exposes the five standard CRUD operations:

- POST   /customers          – create a customer
- GET    /customers          – list all customers
- GET    /customers/{id}     – get a single customer
- PUT    /customers/{id}     – fully update a customer
- DELETE /customers/{id}     – delete a customer
"""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, HTTPException, status

from app.data.mock_store import customer_store
from app.models.customer import CustomerCreate, CustomerResponse, CustomerUpdate
from app.services.customer_service import CustomerNotFoundError, CustomerService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/customers", tags=["customers"])


# ---------------------------------------------------------------------------
# Dependency
# ---------------------------------------------------------------------------


def get_customer_service() -> CustomerService:
    """FastAPI dependency that provides a ``CustomerService`` backed by the global store."""
    return CustomerService(customer_store)


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------


@router.post(
    "/",
    response_model=CustomerResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new customer",
)
def create_customer(
    payload: CustomerCreate,
    service: CustomerService = Depends(get_customer_service),
) -> CustomerResponse:
    """Create a new customer record.

    Args:
        payload: Customer data to create. ``firstname``, ``email``, and ``phone`` are mandatory.
        service: Injected ``CustomerService`` instance.

    Returns:
        The newly created customer including its server-assigned ID.
    """
    customer = service.create_customer(payload)
    return customer


@router.get(
    "/",
    response_model=list[CustomerResponse],
    status_code=status.HTTP_200_OK,
    summary="List all customers",
)
def list_customers(
    service: CustomerService = Depends(get_customer_service),
) -> list[CustomerResponse]:
    """Return all customers currently in the store.

    Args:
        service: Injected ``CustomerService`` instance.

    Returns:
        A list of all customer records.
    """
    return service.get_all_customers()


@router.get(
    "/{customer_id}",
    response_model=CustomerResponse,
    status_code=status.HTTP_200_OK,
    summary="Get a customer by ID",
)
def get_customer(
    customer_id: str,
    service: CustomerService = Depends(get_customer_service),
) -> CustomerResponse:
    """Retrieve a single customer by their unique ID.

    Args:
        customer_id: UUID of the customer to retrieve.
        service: Injected ``CustomerService`` instance.

    Returns:
        The matching customer record.

    Raises:
        HTTPException: 404 if the customer does not exist.
    """
    try:
        return service.get_customer(customer_id)
    except CustomerNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.put(
    "/{customer_id}",
    response_model=CustomerResponse,
    status_code=status.HTTP_200_OK,
    summary="Fully update a customer",
)
def update_customer(
    customer_id: str,
    payload: CustomerUpdate,
    service: CustomerService = Depends(get_customer_service),
) -> CustomerResponse:
    """Fully replace an existing customer's data.

    All mandatory fields (``firstname``, ``email``, ``phone``) must be supplied.

    Args:
        customer_id: UUID of the customer to update.
        payload: Replacement customer data.
        service: Injected ``CustomerService`` instance.

    Returns:
        The updated customer record.

    Raises:
        HTTPException: 404 if the customer does not exist.
    """
    try:
        return service.update_customer(customer_id, payload)
    except CustomerNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.delete(
    "/{customer_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a customer",
)
def delete_customer(
    customer_id: str,
    service: CustomerService = Depends(get_customer_service),
) -> None:
    """Delete a customer from the store.

    Args:
        customer_id: UUID of the customer to delete.
        service: Injected ``CustomerService`` instance.

    Raises:
        HTTPException: 404 if the customer does not exist.
    """
    try:
        service.delete_customer(customer_id)
    except CustomerNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
