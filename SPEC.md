# SPEC.md — Dhaba Express Technical Specification

## 1. Overview

**Dhaba Express** is an interactive terminal-based restaurant order management system built in Python (`>=3.11`, managed via `uv`). It mirrors FastAPI's core patterns (route/command decorators, dataclass/Pydantic-style models, `yield` DB dependency context managers, centralized error handling, async concurrency, and external API calls) so it can evolve seamlessly into a FastAPI + Web Frontend application in Phase 2.

## 2. Configuration (`.env` / `dhaba/config.py`)

| Variable | Default | Type | Purpose |
| :--- | :--- | :--- | :--- |
| `DB_PATH` | `dhaba.db` | `str` | Local SQLite database file path |
| `LOG_FILE` | `dhaba.log` | `str` | Rotating log file path |
| `WEATHER_URL` | `https://api.open-meteo.com/v1/forecast` | `str` | Open-Meteo API endpoint |
| `STOVES` | `2` | `int` | Concurrent cooking limit (`asyncio.Semaphore`) |
| `PAYMENT_TIMEOUT` | `2` | `float` | Max seconds per payment attempt |

## 3. Data Models (`dhaba/models.py`)

- `User(id: int, username: str)`
- `Dish(name: str, price: int, cook_seconds: float)`
- `Order(id: int, user_id: int, dish: str, quantity: int, total: int, status: str = "placed")`
  - Valid statuses: `placed`, `paid`, `cooked`, `delivered`, `failed`, `cancelled` (bonus)

## 4. Database Schema (`dhaba/database.py`)

SQLite tables:
- `users(id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL)`
- `menu(name TEXT PRIMARY KEY, price INTEGER NOT NULL, cook_seconds REAL NOT NULL)`
  - Seeded with: `chai` (80, 0.5s), `naan` (40, 0.5s), `karahi` (1200, 2.0s), `biryani` (350, 1.5s)
- `orders(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, dish TEXT NOT NULL, quantity INTEGER NOT NULL, total INTEGER NOT NULL, status TEXT NOT NULL DEFAULT 'placed')`

`connect()` must be a `@contextmanager` that opens `config.DB_PATH`, sets `db.row_factory = sqlite3.Row`, yields `db`, commits on success, rolls back and re-raises on exception, and always closes the connection.

## 5. Modules & Functional Requirements

### 5.1 Decorators (`dhaba/decorators.py`)
- `@command(name: str)`: Registers `func` in `COMMANDS[name]` and returns `func`.
- `@async_timer(func)`: Preserves metadata via `@wraps(func)`, times execution with `time.perf_counter()`, and logs `INFO` message `"<func_name> took <elapsed>s"` in a `finally` block (even if an exception occurs).
- `@retry(times: int, on: type[Exception])`: Retries an async function up to `times` total attempts **only** when `on` is raised. Logs a `WARNING` on each failed attempt, and re-raises on the final attempt. Other exception types propagate immediately on attempt 1.

### 5.2 Accounts (`dhaba/accounts.py`)
- `register(username: str, password: str) -> User`:
  - Rejects passwords `< 8` characters with `DhabaError`.
  - Hashes password with `argon2.PasswordHasher`.
  - Inserts using `?` placeholders; maps `sqlite3.IntegrityError` to `UsernameTaken(username)`.
- `login(username: str, password: str) -> User`:
  - Queries user with `?` placeholder.
  - Verifies Argon2 hash; raises `LoginFailed()` for both missing user and `VerifyMismatchError`.

### 5.3 Orders (`dhaba/orders.py`)
- `get_menu() -> dict[str, Dish]`: Returns `{name: Dish}` from the `menu` table.
- `place_order(user: User, dish_name: str, quantity: int = 1) -> Order`:
  - Validates dish exists in menu and `1 <= quantity <= 20`, else raises `BadOrder`.
  - Computes `total = dish.price * quantity`, inserts row, logs `INFO`, returns `Order`.
- `orders_of(user: User) -> list[Order]`: Returns only orders belonging to `user.id`.
- `orders_with_status(status: str) -> list[Order]`: Returns all orders matching `status`.
- `set_status(order: Order, status: str) -> None`: Updates `order.status` and database row, logs `INFO`.
- `all_orders() -> Iterator[Order]`: Streams rows one by one using `yield`.
- *(Bonus)* `cancel_order(user: User, order_id: int) -> Order`: Cancels an order owned by `user` only if its status is `"placed"`; otherwise raises `BadOrder`.

### 5.4 External Services (`dhaba/services.py`)
- `@retry(times=3, on=PaymentFailed) async def take_payment(order: Order) -> None`:
  - Wraps `await call_payment_company(order)` inside `asyncio.timeout(config.PAYMENT_TIMEOUT)`.
  - Converts `(TimeoutError, ConnectionError)` into `PaymentFailed(order.id)`.
- `async def delivery_minutes(client: httpx2.AsyncClient) -> int`:
  - Requests `config.WEATHER_URL` with `params=KARACHI`, calls `raise_for_status()`, parses `data["current"]["precipitation"]`.
  - Returns `50` if `precipitation > 0`, else `30`.
  - On any HTTP, network, or JSON/key error: logs a `WARNING` and returns `30`.

### 5.5 Kitchen (`dhaba/kitchen.py`)
- `async def process_order(order: Order, dish: Dish, stoves: asyncio.Semaphore) -> None`:
  - Calls `await take_payment(order)`; on `PaymentFailed`, logs error, calls `set_status(order, "failed")`, and returns.
  - Calls `set_status(order, "paid")`.
  - Acquires `async with stoves:`, sleeps `dish.cook_seconds`, calls `set_status(order, "cooked")`.
  - Waits `0.2` seconds for delivery rider, calls `set_status(order, "delivered")`.
- `@async_timer async def process_all() -> tuple[list[Order], int]`:
  - Loads `"placed"` orders and menu, creates `Semaphore(config.STOVES)` and one `httpx2.AsyncClient(timeout=5)`.
  - Inside `asyncio.TaskGroup()`, runs `delivery_minutes(client)` and `process_order(...)` for every waiting order concurrently.
  - Returns `(waiting_orders, minutes)`.

### 5.6 Reporting & Terminal CLI (`dhaba/report.py`, `dhaba/app.py`)
- `build_report(orders: Iterable[Order]) -> dict`:
  - Returns `{"orders": int, "by_status": dict[str, int], "revenue": int, "best_seller": str | None}`.
  - `revenue` and dish counts include **only** `"delivered"` orders.
- `save_report(report: dict, path: str = "report.json") -> None`: Writes formatted JSON using `with open(...)`.
- CLI Commands in `dhaba/app.py`:
  - `register <username>`, `login <username>`, `menu` (provided)
  - `order <dish> [quantity=1]` — requires login, validates integer quantity, places order.
  - `my-orders` — requires login, lists user's orders (`Order <id>: <qty> x <dish>, Rs <total> [<status>]`).
  - `cook` — requires login, runs `process_all()`, prints each order status + delivery time.
  - `report` — requires login, builds report from `orders.all_orders()`, saves to `report.json`, prints summary.
  - *(Bonus)* `cancel <order_id>` — requires login, cancels user's unpaid (`placed`) order.

## 6. Phase 2 Roadmap (Post-Terminal Verification)
After all terminal tests and end-to-end flows pass, Dhaba Express will be extended with:
- FastAPI HTTP API (`@command` → `@app.get`/`@app.post`, dataclasses → Pydantic schemas, `connect()` → FastAPI `Depends` with `yield`, `DhabaError` → exception handler).
- Branded Web Frontend following `DESIGN.md`.
