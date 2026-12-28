# Dhaba Express Online — Specification

Phase 2 of Dhaba Express: a full **FastAPI** REST API with SQLModel ORM, JWT authentication, role-based access control, background kitchen processing with live weather delivery estimates, Server-Sent Events (SSE) order tracking, and a pre-built web frontend (`app/static/`).

## 1. Goals & Scope
- Customers can register, log in, browse/filter the menu, place multi-dish orders, cancel `placed` orders, and watch order status updates live.
- Staff can trigger the kitchen (`Start cooking`), which pays, cooks (respecting limited stoves), and delivers waiting orders in the background, and view sales reports.
- Ready-made test suite (`tests/test_1_setup.py` through `tests/test_7_live.py`, **67 tests**) defines the exact contract. **Do not modify `tests/`.**

## 2. Tech Stack
- **API Framework:** FastAPI (`fastapi[standard]`)
- **ORM / DB:** SQLModel (SQLite locally for dev/tests; PostgreSQL via `psycopg[binary]` optional for local/cloud deployment)
- **Validation & Settings:** Pydantic v2 + `pydantic-settings`
- **Auth & Security:** OAuth2 Password Flow, PyJWT (`HS256`), `pwdlib[argon2]`
- **Async & HTTP:** `asyncio.TaskGroup`, `asyncio.Semaphore`, `asyncio.timeout`, `httpx2`
- **Frontend:** Ready-made static HTML/CSS/JS in `app/static/` served at `/`

## 3. Ready-Made vs. To Implement
- **Already Ready (do not break):**
  - `app/models.py`, `app/errors.py`, `app/logs.py`, `app/retry.py`, `app/payment_company.py`, `app/static/`, `tests/`
- **Files You Implement (12 files):**
  - Milestone 1: `app/config.py`, `app/database.py`, `app/main.py`
  - Milestone 2: `app/schemas.py`
  - Milestone 3: `app/routers/menu.py`
  - Milestone 4: `app/security.py`, `app/routers/auth.py`
  - Milestone 5: `app/routers/orders.py`
  - Milestone 6: `app/services.py`, `app/kitchen.py`, `app/routers/kitchen.py`
  - Milestone 7: `app/routers/orders.py` (SSE `/events`), `app/routers/reports.py`

## 4. API Endpoints
| Method | Path | Access | Purpose |
| --- | --- | --- | --- |
| `GET` | `/health` | Public | Health check (`{"status": "ok", "app": ...}`) |
| `GET` | `/menu` | Public | List available dishes with optional `max_price`, `spicy`, `search` filters |
| `GET` | `/menu/{dish_id}` | Public | Single dish details (`404` if missing) |
| `POST` | `/auth/register` | Public | Register a new `customer` account (`201`) |
| `POST` | `/auth/token` | Public | OAuth2 form login returning Bearer JWT |
| `GET` | `/auth/me` | Auth | Current logged-in user (`UserPublic`) |
| `POST` | `/orders` | Auth | Place multi-dish order (`201`), server calculates totals |
| `GET` | `/orders` | Auth | List current user's orders (supports `limit`) |
| `GET` | `/orders/{order_id}` | Owner/Staff | Get single order (`404` for another customer's order) |
| `POST` | `/orders/{order_id}/cancel` | Owner/Staff | Cancel only if `placed` (`409` otherwise) |
| `GET` | `/orders/{order_id}/events` | Owner/Staff | SSE stream of live order status updates |
| `POST` | `/kitchen/cook` | Staff (`403`) | Atomically claim `placed` orders and cook in background (`202`) |
| `GET` | `/reports/sales` | Staff (`403`) | Aggregate orders, status counts, revenue, and best seller |

## 5. Order Lifecycle
```text
placed -> paying -> paid -> cooking -> delivered
                 \-> failed
placed -> cancelled
```
- Final statuses: `delivered`, `failed`, `cancelled`.
- `claim_waiting_orders()` atomically moves `placed` → `paying` in SQL so clicking **Start cooking** twice never double-charges an order.

## 6. Security Requirements
1. Never trust `price`, `total`, `unit_price`, or `user_id` from client input — always compute from DB and JWT.
2. Never return SQLModel table objects directly — use `*Public` Pydantic schemas so `password_hash` and internal fields stay hidden.
3. Return the same `401` message and verify against `DUMMY_HASH` when username is unknown so timing does not leak valid usernames.
4. Return `404` (not `403`) when a customer requests another customer's order.
5. Enforce `403` (`Staff only`) on `/kitchen/cook` and `/reports/sales` for non-staff users.
6. Keep `.env`, `db/`, and `logs/` out of Git. Use a cryptographically random 64-character hex `SECRET_KEY`.

## 7. Frontend Notes (`app/static/`)
The frontend is **already built and ready** (`index.html`, `style.css`, `app.js`). It is mounted at `/` **after** all API routers in `app/main.py` and uses `fetch()` with `Authorization: Bearer <token>`:
- Stores JWT in `sessionStorage` (no cookies needed).
- Sends `application/x-www-form-urlencoded` to `POST /auth/token` and JSON to `/auth/register` and `/orders`.
- Streams SSE from `GET /orders/{order_id}/events` using `fetch()` + `TextDecoderStream` (since native `EventSource` cannot send custom `Authorization` headers).
- Switches automatically between the Customer view (menu, cart, order history, live status) and Staff view (Start cooking, sales report) based on `me.role`.
