from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Address(_Strict):
    city: str
    street: str
    house: str
    apartment: str | None = None
    postcode: str


class Item(_Strict):
    name: str
    size: str
    qty: int


class Order(_Strict):
    id: UUID
    address: Address
    items: list[Item]
    status: str
    totalAmount: Decimal
    currency: str
    deliveryZone: str
    cancellationReason: str | None = None


class OrderSummary(_Strict):
    id: UUID
    status: str
    totalAmount: Decimal
    currency: str
    deliveryZone: str


class ApiError(_Strict):
    timestamp: str
    status: int
    error: str
    message: str | None = None
    path: str