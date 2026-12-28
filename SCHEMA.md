# Dhaba Express Online — Database & API Schemas

Reference guide so you can write `app/schemas.py` and understand the database tables (for both SQLite and PostgreSQL).

---

## 1. Database Tables (from `app/models.py`)

`SQLModel.metadata.create_all(engine)` creates these tables automatically on startup. Below is the exact PostgreSQL DDL equivalent if you want to inspect or reason about the schema directly.

```sql
CREATE TABLE "user" (
    id            SERIAL PRIMARY KEY,
    username      VARCHAR NOT NULL UNIQUE,
    password_hash VARCHAR NOT NULL,
    role          VARCHAR NOT NULL DEFAULT 'customer',  -- 'customer' or 'staff'
    created_at    TIMESTAMPTZ NOT NULL
);
CREATE INDEX ix_user_username ON "user" (username);

CREATE TABLE dish (
    id        SERIAL PRIMARY KEY,
    name      VARCHAR NOT NULL UNIQUE,
    price     INTEGER NOT NULL,             -- in rupees
    spicy     BOOLEAN NOT NULL DEFAULT FALSE,
    available BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE "order" (
    id               SERIAL PRIMARY KEY,
    user_id          INTEGER NOT NULL REFERENCES "user"(id),
    status           VARCHAR NOT NULL DEFAULT 'placed',
    total            INTEGER NOT NULL DEFAULT 0,
    address          VARCHAR NOT NULL,
    note             VARCHAR NULL,
    delivery_minutes INTEGER NULL,
    created_at       TIMESTAMPTZ NOT NULL
);
CREATE INDEX ix_order_user_id ON "order" (user_id);
CREATE INDEX ix_order_status  ON "order" (status);

CREATE TABLE orderitem (
    id         SERIAL PRIMARY KEY,
    order_id   INTEGER NOT NULL REFERENCES "order"(id),
    dish_id    INTEGER NOT NULL REFERENCES dish(id),
    dish_name  VARCHAR NOT NULL,
    quantity   INTEGER NOT NULL,
    unit_price INTEGER NOT NULL,            -- price snapshot on order day
    line_total INTEGER NOT NULL
);
CREATE INDEX ix_orderitem_order_id ON orderitem (order_id);
```

### Relationships
- `User (1)` → `Order (N)` via `order.user_id`
- `Order (1)` → `OrderItem (N)` via `orderitem.order_id`
- `Dish (1)` → `OrderItem (N)` via `orderitem.dish_id`

### Seed Menu (`MENU` in `app/models.py`)
| Name | Price (Rs) | Spicy | Available |
| --- | --- | --- | --- |
| Chai | 80 | No | Yes |
| Naan | 40 | No | Yes |
| Lassi | 150 | No | Yes |
| Daal | 250 | No | Yes |
| Biryani | 350 | Yes | Yes |
| Seekh Kabab | 450 | Yes | Yes |
| Karahi | 1200 | Yes | Yes |
| Nihari | 600 | Yes | No (sold out) |

---

## 2. Pydantic API Schemas (for `app/schemas.py`)

Use these exact field names, types, and rules so Milestone 2 (`test_2_schemas.py`) and the frontend (`app/static/app.js`) match:

### Shared Types
- `OrderStatus = Literal["placed", "paying", "paid", "cooking", "delivered", "failed", "cancelled"]`
- `FINAL_STATUSES = ("delivered", "failed", "cancelled")`

### Users
- **`UserCreate`**
  - `username: str` — `min_length=3`, `max_length=20`, `pattern=r"^[a-z0-9_]+$"`
  - `password: str` — `min_length=8`, `max_length=64`
  - `@field_validator("username", mode="before")`: strip whitespace and lowercase string before pattern check.
- **`UserPublic`** (`ConfigDict(from_attributes=True)`)
  - `id: int`
  - `username: str`
  - `role: str`
  - *(Never include `password_hash`.)*
- **`Token`**
  - `access_token: str`
  - `token_type: str = "bearer"`

### Menu
- **`DishPublic`** (`ConfigDict(from_attributes=True)`)
  - `id: int`
  - `name: str`
  - `price: int`
  - `spicy: bool`
  - *(Never include `available`.)*
- **`MenuFilter`** (`ConfigDict(extra="forbid")`)
  - `max_price: int | None = Field(default=None, ge=1)`
  - `spicy: bool | None = None`
  - `search: str | None = Field(default=None, max_length=30)`

### Orders
- **`OrderItemIn`**
  - `dish_id: int = Field(ge=1)`
  - `quantity: int = Field(default=1, ge=1, le=20)`
- **`OrderCreate`**
  - `items: list[OrderItemIn] = Field(min_length=1, max_length=10)`
  - `address: str = Field(min_length=10, max_length=200)`
  - `note: str | None = Field(default=None, max_length=200)`
  - `@field_validator("address", mode="before")`: strip leading/trailing whitespace.
  - `@field_validator("items")`: raise `ValueError("Each dish can appear only once")` if duplicate `dish_id`s exist.
- **`OrderItemPublic`** (`ConfigDict(from_attributes=True)`)
  - `dish_id: int`
  - `dish_name: str`
  - `quantity: int`
  - `unit_price: int`
  - `line_total: int`
- **`OrderPublic`** (`ConfigDict(from_attributes=True)`)
  - `id: int`
  - `status: OrderStatus`
  - `total: int`
  - `address: str`
  - `note: str | None`
  - `delivery_minutes: int | None`
  - `created_at: datetime`
  - `items: list[OrderItemPublic]`
  - `@computed_field @property def item_count(self) -> int`: sum of `item.quantity` for all items.
- **`StatusEvent`**
  - `order_id: int`
  - `status: OrderStatus`
  - `delivery_minutes: int | None = None`

### Kitchen & Reports
- **`CookStarted`**
  - `waiting: int`
- **`SalesReport`**
  - `orders: int`
  - `by_status: dict[str, int]`
  - `revenue: int`
  - `best_seller: str | None`
