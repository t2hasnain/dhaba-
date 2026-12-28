# Dhaba Express Online — Implementation Plan

Follow the 7 milestones in order. Do not move on until the current milestone's tests pass.

## Environment Setup (Before Milestone 1)
1. Install dependencies:
   ```powershell
   uv sync
   ```
2. Create `.env` from `.env.example` (never commit `.env`):
   - Generate a strong secret key:
     ```powershell
     uv run python -c "import secrets; print(secrets.token_hex(32))"
     ```
   - Set `SECRET_KEY=<generated-64-char-hex>`
   - Set `TOKEN_MINUTES=30`
   - Change `STAFF_PASSWORD` to a strong password (min 8 chars)
   - Keep `DATABASE_URL=sqlite:///./db/dhaba.db` for local dev, **or** switch to PostgreSQL later (`uv add "psycopg[binary]"` and `DATABASE_URL=postgresql+psycopg://...`).

## Milestone 1 — App Setup & Middleware
- Files: `app/config.py`, `app/database.py`, `app/main.py`
- Implement `Settings` validation rules (`Field()` bounds), `init_db()` (only call `mkdir` when URL starts with `sqlite`), `get_session()`, `add_process_time` middleware, `dhaba_error_handler`, and `GET /health`.
- Verify: `uv run pytest tests/test_1_setup.py -x`

## Milestone 2 — Pydantic Schemas
- File: `app/schemas.py`
- Implement all input/output schemas listed in `SCHEMA.md`.
- Verify: `uv run pytest tests/test_2_schemas.py -x`

## Milestone 3 — Menu Router
- File: `app/routers/menu.py`
- Implement `GET /menu` with `MenuFilter` query params (`max_price`, `spicy`, `search`) and `GET /menu/{dish_id}` (`404` when missing).
- Verify: `uv run pytest tests/test_3_menu.py -x`

## Milestone 4 — Authentication & Roles
- Files: `app/security.py`, `app/routers/auth.py`
- Implement Argon2 hashing, `DUMMY_HASH` timing-safe login, JWT creation/decoding, `get_current_user`, `require_staff`, `ensure_staff_account`, and `/auth/register`, `/auth/token`, `/auth/me`.
- Verify: `uv run pytest tests/test_4_auth.py -x`

## Milestone 5 — Orders CRUD & Cancellation
- File: `app/routers/orders.py`
- Implement `POST /orders`, `GET /orders`, `GET /orders/{order_id}`, `POST /orders/{order_id}/cancel` with server-side price lookup, owner checks (`404`), and `409` when cancelling past `placed`.
- Verify: `uv run pytest tests/test_5_orders.py -x`

## Milestone 6 — Async Services & Background Kitchen
- Files: `app/services.py`, `app/kitchen.py`, `app/routers/kitchen.py`
- Implement shared lifespan `weather_client`, `delivery_minutes()` with safe fallback to `30`, `@retry(times=3, on=PaymentFailed)` `take_payment()`, `process_order()`, `process_all()` (`TaskGroup` + `Semaphore`), and staff-only `POST /kitchen/cook` (`202 Accepted` + `BackgroundTasks`).
- Verify: `uv run pytest tests/test_6_kitchen.py -x`

## Milestone 7 — Live Updates (SSE) & Sales Report
- Files: `app/routers/orders.py` (`GET /orders/{order_id}/events`), `app/routers/reports.py` (`GET /reports/sales`)
- Stream `StatusEvent` updates until a final status (`delivered`, `failed`, `cancelled`) or `events_max_seconds` timeout.
- Build sales report from `delivered` orders only using `Counter`.
- Verify: `uv run pytest tests/test_7_live.py -x`
- Full check: `uv run pytest` (expect **67 passed**)

## Optional: PostgreSQL & Deployment
- Local/Cloud PostgreSQL (Neon or Supabase):
  1. `uv add "psycopg[binary]"`
  2. Set `DATABASE_URL=postgresql+psycopg://user:password@host/dbname?sslmode=require` in `.env` or host env vars.
  3. Always keep `tests/conftest.py` using its isolated temporary SQLite DB so `pytest` stays fast.
- For hosting with reliable `BackgroundTasks` and SSE streaming, prefer an always-on host (Railway / Render / Heroku) over serverless functions (Vercel).
