"""Service layer for customer CRUD operations.

All business logic for creating, reading, updating, and deleting customers
is encapsulated here so that the router remains thin.
"""

from __future__ import annotations

import logging

from app.data.mock_store import CustomerStore, generate_id
from app.models.customer import CustomerCreate, CustomerResponse, CustomerUpdate

logger = logging.getLogger(__name__)


class CustomerNotFoundError(Exception):
    """Raised when a customer with the given ID does not exist in the store."""

    def __init__(self, customer_id: str) -> None:
        """Initialise with the missing customer ID."""
        self.customer_id = customer_id
        super().__init__(f"Customer with id '{customer_id}' not found.")


class CustomerService:
    """Provides CRUD operations for the Customer resource.

    All data is persisted in the supplied in-memory ``CustomerStore``.
    """

    def __init__(self, store: CustomerStore) -> None:
        """Initialise the service with a customer store.

        Args:
            store: The mutable mapping that acts as the data store.
        """
        self._store = store

    def create_customer(self, payload: CustomerCreate) -> CustomerResponse:
        """Create a new customer and persist it in the store.

        Args:
            payload: Validated customer creation data.

        Returns:
            The newly created ``CustomerResponse`` including its assigned ID.
        """
        customer_id = generate_id()
        customer = CustomerResponse(id=customer_id, **payload.model_dump())
        self._store[customer_id] = customer
        logger.info("Created customer id=%s email=%s", customer_id, customer.email)
        return customer

    def get_all_customers(self) -> list[CustomerResponse]:
        """Retrieve all customers from the store.

        Returns:
            A list of all ``CustomerResponse`` objects in the store.
        """
        customers = list(self._store.values())
        logger.debug("Fetched %d customers", len(customers))
        return customers

    def get_customer(self, customer_id: str) -> CustomerResponse:
        """Retrieve a single customer by ID.

        Args:
            customer_id: The unique identifier of the customer.

        Returns:
            The ``CustomerResponse`` for the given ID.

        Raises:
            CustomerNotFoundError: If no customer with the given ID exists.
        """
        customer = self._store.get(customer_id)
        if customer is None:
            logger.warning("Customer not found id=%s", customer_id)
            raise CustomerNotFoundError(customer_id)
        logger.debug("Fetched customer id=%s", customer_id)
        return customer

    def update_customer(self, customer_id: str, payload: CustomerUpdate) -> CustomerResponse:
        """Fully replace an existing customer's data.

        Args:
            customer_id: The unique identifier of the customer to update.
            payload: Validated replacement data for the customer.

        Returns:
            The updated ``CustomerResponse``.

        Raises:
            CustomerNotFoundError: If no customer with the given ID exists.
        """
        if customer_id not in self._store:
            logger.warning("Update failed – customer not found id=%s", customer_id)
            raise CustomerNotFoundError(customer_id)
        updated = CustomerResponse(id=customer_id, **payload.model_dump())
        self._store[customer_id] = updated
        logger.info("Updated customer id=%s", customer_id)
        return updated

    def delete_customer(self, customer_id: str) -> None:
        """Remove a customer from the store.

        Args:
            customer_id: The unique identifier of the customer to delete.

        Raises:
            CustomerNotFoundError: If no customer with the given ID exists.
        """
        if customer_id not in self._store:
            logger.warning("Delete failed – customer not found id=%s", customer_id)
            raise CustomerNotFoundError(customer_id)
        del self._store[customer_id]
        logger.info("Deleted customer id=%s", customer_id)
