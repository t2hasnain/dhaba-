"""What comes in and what goes out, with Pydantic. (Milestone 2)

Table models (models.py) stay inside the app. These schemas are the public shape
of our API: they check every request and decide every answer.

Docs: https://pydantic.dev/docs/validation/latest/concepts/models/
      https://pydantic.dev/docs/validation/latest/concepts/fields/
      https://pydantic.dev/docs/validation/latest/concepts/validators/
Test: uv run pytest tests/test_2_schemas.py -x
"""

from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, computed_field, field_validator

# READY: the only statuses an order can have, and the ones where it stops
OrderStatus = Literal["placed", "paying", "paid", "cooking", "delivered", "failed", "cancelled"]
FINAL_STATUSES = ("delivered", "failed", "cancelled")


# ---------- Users ----------

class UserCreate(BaseModel):
    """TODO: username: 3 to 20 characters, only a-z, 0-9 and _  (pattern=r"^[a-z0-9_]+$")
             password: 8 to 64 characters
       Add a @field_validator("username", mode="before") that strips spaces and makes it
       lower case, so " Sara_1 " becomes "sara_1" BEFORE the pattern is checked."""


class UserPublic(BaseModel):
    """TODO: id, username, role. It reads table objects: ConfigDict(from_attributes=True)."""


class Token(BaseModel):
    """TODO: access_token (text) and token_type (text, default "bearer")."""


# ---------- Menu ----------

class DishPublic(BaseModel):
    """TODO: id, name, price, spicy. from_attributes=True. NOT "available"."""


class MenuFilter(BaseModel):
    """TODO: the query parameters of GET /menu, all optional (default None):
       max_price (1 or more), spicy (True or False), search (at most 30 characters).
       Refuse unknown parameters: ConfigDict(extra="forbid")."""


# ---------- Orders ----------

class OrderItemIn(BaseModel):
    """TODO: dish_id (1 or more) and quantity (1 to 20, default 1)."""


class OrderCreate(BaseModel):
    """TODO: items: a list of OrderItemIn, 1 to 10 of them
             address: 10 to 200 characters. A "before" validator removes spaces at both ends
             note: optional text, at most 200 characters (default None)
       Add a @field_validator("items"): the same dish_id twice raises ValueError,
       with the words "only once" in the message."""


class OrderItemPublic(BaseModel):
    """TODO: dish_id, dish_name, quantity, unit_price, line_total. from_attributes=True."""


class OrderPublic(BaseModel):
    """TODO: id, status (OrderStatus), total, address, note (text or None),
       delivery_minutes (number or None), created_at (datetime), items (list of OrderItemPublic).
       from_attributes=True. Add a @computed_field item_count: the sum of all quantities."""


class StatusEvent(BaseModel):
    """TODO: one message of the live stream: order_id, status (OrderStatus),
       delivery_minutes (number or None, default None)."""


# ---------- Kitchen and reports ----------

class CookStarted(BaseModel):
    """TODO: waiting (a whole number)."""


class SalesReport(BaseModel):
    """TODO: orders (number), by_status (dict of text to number), revenue (number),
       best_seller (text or None)."""
