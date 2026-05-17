"""Pydantic models for the Customer resource."""

from __future__ import annotations

from pydantic import BaseModel, EmailStr, Field, field_validator


class CustomerBase(BaseModel):
    """Base model containing all customer fields.

    Mandatory fields: firstname, email, phone.
    Optional fields: lastname, address, city, state, zip_code.
    """

    firstname: str = Field(..., min_length=1, max_length=100, description="Customer's first name")
    lastname: str | None = Field(default=None, max_length=100, description="Customer's last name")
    email: EmailStr = Field(..., description="Customer's email address")
    phone: str = Field(..., description="Customer's phone number")
    address: str | None = Field(default=None, max_length=255, description="Street address")
    city: str | None = Field(default=None, max_length=100, description="City")
    state: str | None = Field(default=None, max_length=100, description="State")
    zip_code: str | None = Field(default=None, max_length=20, description="ZIP / postal code")

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        """Validate that the phone number contains only digits, spaces, hyphens, or plus sign."""
        stripped = value.strip()
        if not stripped:
            raise ValueError("Phone number must not be empty.")
        allowed = set("0123456789 +-.()")
        if not all(ch in allowed for ch in stripped):
            raise ValueError(
                "Phone number may only contain digits, spaces, and the characters: + - . ( )"
            )
        return stripped

    @field_validator("firstname")
    @classmethod
    def validate_firstname(cls, value: str) -> str:
        """Strip whitespace and ensure first name is not blank."""
        stripped = value.strip()
        if not stripped:
            raise ValueError("First name must not be blank.")
        return stripped


class CustomerCreate(CustomerBase):
    """Schema used when creating a new customer (POST)."""

    pass


class CustomerUpdate(CustomerBase):
    """Schema used when fully updating an existing customer (PUT).

    Mandatory fields (firstname, email, phone) must still be supplied.
    """

    pass


class CustomerResponse(CustomerBase):
    """Schema returned in API responses; includes the server-assigned customer ID."""

    id: str = Field(..., description="Unique customer identifier (UUID)")

    model_config = {"from_attributes": True}
