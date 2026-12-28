"""What comes in and what goes out, with Pydantic. (Milestone 2)

Table models (models.py) stay inside the app. These schemas are the public shape
of our API: they check every request and decide every answer.

Docs: https://pydantic.dev/docs/validation/latest/concepts/models/
      https://pydantic.dev/docs/validation/latest/concepts/fields/
      https://pydantic.dev/docs/validation/latest/concepts/validators/
Test: uv run pytest tests/test_2_schemas.py -x
"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, computed_field, field_validator

# READY: the only statuses an order can have, and the ones where it stops
OrderStatus = Literal["placed", "paying", "paid", "cooking", "delivered", "failed", "cancelled"]
FINAL_STATUSES = ("delivered", "failed", "cancelled")


# ---------- Users ----------

class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=20, pattern=r"^[a-z0-9_]+$")
    password: str = Field(min_length=8, max_length=64)

    @field_validator("username", mode="before")
    @classmethod
    def clean_username(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip().lower()
        return value


class UserPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    role: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- Menu ----------

class DishPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    price: int
    spicy: bool


class DishAdminPublic(DishPublic):
    available: bool


class DishCreate(BaseModel):
    name: str = Field(min_length=2, max_length=40)
    price: int = Field(ge=1, le=50000)
    spicy: bool = False
    available: bool = True

    @field_validator("name", mode="before")
    @classmethod
    def clean_name(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip()
        return value


class DishUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=40)
    price: int | None = Field(default=None, ge=1, le=50000)
    spicy: bool | None = None
    available: bool | None = None

    @field_validator("name", mode="before")
    @classmethod
    def clean_name(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip()
        return value


class MenuFilter(BaseModel):
    model_config = ConfigDict(extra="forbid")

    max_price: int | None = Field(default=None, ge=1)
    spicy: bool | None = None
    search: str | None = Field(default=None, max_length=30)


# ---------- Orders ----------

class OrderItemIn(BaseModel):
    dish_id: int = Field(ge=1)
    quantity: int = Field(default=1, ge=1, le=20)


class OrderCreate(BaseModel):
    items: list[OrderItemIn] = Field(min_length=1, max_length=10)
    address: str = Field(min_length=10, max_length=200)
    note: str | None = Field(default=None, max_length=200)

    @field_validator("address", mode="before")
    @classmethod
    def clean_address(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator("items")
    @classmethod
    def no_duplicate_dishes(cls, items: list[OrderItemIn]) -> list[OrderItemIn]:
        ids = [item.dish_id for item in items]
        if len(ids) != len(set(ids)):
            raise ValueError("Each dish can appear only once")
        return items


class OrderItemPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    dish_id: int
    dish_name: str
    quantity: int
    unit_price: int
    line_total: int


class OrderPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: OrderStatus
    total: int
    address: str
    note: str | None
    delivery_minutes: int | None
    created_at: datetime
    items: list[OrderItemPublic]

    @computed_field
    @property
    def item_count(self) -> int:
        return sum(item.quantity for item in self.items)


class StatusEvent(BaseModel):
    order_id: int
    status: OrderStatus
    delivery_minutes: int | None = None


# ---------- Kitchen and reports ----------

class CookStarted(BaseModel):
    waiting: int


class SalesReport(BaseModel):
    orders: int
    by_status: dict[str, int]
    revenue: int
    best_seller: str | None
