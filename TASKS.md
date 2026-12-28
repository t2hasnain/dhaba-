# Dhaba Express Online — Tasks

## Setup
- [x] Create `.env` with a strong 64-char hex `SECRET_KEY` and `TOKEN_MINUTES=30` (never committed)
- [x] Run `uv sync`
- [ ] Change `STAFF_PASSWORD` in `.env`
- [ ] (Optional) Install `uv add "psycopg[binary]"` and set PostgreSQL `DATABASE_URL` in `.env`

## Milestone 1 — Setup (`test_1_setup.py`)
- [x] Complete `app/config.py` (`Settings` fields + `Field()` constraints)
- [x] Complete `app/database.py` (`init_db()` with SQLite-only `mkdir`, `get_session()`)
- [x] Complete `app/main.py` (`add_process_time` middleware, `dhaba_error_handler`, `GET /health`)
- [x] Run `uv run pytest tests/test_1_setup.py -x`

## Milestone 2 — Schemas (`test_2_schemas.py`)
- [x] Complete `app/schemas.py` (`UserCreate`, `UserPublic`, `Token`, `DishPublic`, `MenuFilter`, `OrderItemIn`, `OrderCreate`, `OrderItemPublic`, `OrderPublic`, `StatusEvent`, `CookStarted`, `SalesReport`)
- [x] Run `uv run pytest tests/test_2_schemas.py -x`

## Milestone 3 — Menu (`test_3_menu.py`)
- [x] Complete `app/routers/menu.py` (`GET /menu` with filters, `GET /menu/{dish_id}`)
- [x] Run `uv run pytest tests/test_3_menu.py -x`

## Milestone 4 — Auth (`test_4_auth.py`)
- [x] Complete `app/security.py` (`hash_password`, `verify_password`, `authenticate`, `create_access_token`, `get_current_user`, `require_staff`, `ensure_staff_account`)
- [x] Complete `app/routers/auth.py` (`POST /auth/register`, `POST /auth/token`, `GET /auth/me`)
- [x] Run `uv run pytest tests/test_4_auth.py -x`

## Milestone 5 — Orders (`test_5_orders.py`)
- [x] Complete `app/routers/orders.py` (`POST /orders`, `GET /orders`, `GET /orders/{order_id}`, `POST /orders/{order_id}/cancel`)
- [x] Run `uv run pytest tests/test_5_orders.py -x`

## Milestone 6 — Kitchen (`test_6_kitchen.py`)
- [x] Complete `app/services.py` (`weather_client`, `delivery_minutes`, `take_payment` with `@retry`)
- [x] Complete `app/kitchen.py` (`process_order`, `process_all`)
- [x] Complete `app/routers/kitchen.py` (`POST /kitchen/cook` returning `202` + `BackgroundTasks`)
- [x] Run `uv run pytest tests/test_6_kitchen.py -x`

## Milestone 7 — Live SSE & Reports (`test_7_live.py`)
- [x] Complete `GET /orders/{order_id}/events` in `app/routers/orders.py`
- [x] Complete `app/routers/reports.py` (`GET /reports/sales`)
- [x] Run `uv run pytest tests/test_7_live.py -x`
- [x] Run full suite: `uv run pytest` (67/67 passing)

## Final Verification & Hand-In
- [ ] Start app with `uv run fastapi dev` and test full flow at `http://127.0.0.1:8000`
- [ ] Verify `/docs` shows all endpoints and schemas cleanly
- [x] Confirm `.env`, `db/`, and `logs/` are **not** tracked by Git
- [ ] Record short demo video or screenshots (register → order → staff cook → live delivered)
