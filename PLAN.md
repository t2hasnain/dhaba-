# PLAN.md — Dhaba Express Implementation Plan

## Phase 0: Project Setup, Documentation & Branding
- Initialize Git repository on `main`, connect `origin` to `https://github.com/t2hasnain/dhaba-.git`.
- Verify `.gitignore` excludes `.env`, `*.db`, `*.log`, `.venv/`, `report.json`.
- Author `AGENTS.md`, `SPEC.md`, `PLAN.md`, `TASKS.md`, `SECURITY.md`, and `DESIGN.md`.
- Generate brand logo (`assets/logo.png`).
- Commit on `feat/docs-and-branding`, merge into `main`, push to GitHub.

## Phase 1: Core Infrastructure (Milestones 1–3)
- **Milestone 1 (`feat/milestone-1-database`)**:
  - Implement `connect()` context manager in `dhaba/database.py`.
  - Verify with `uv run pytest tests/test_1_database.py`.
- **Milestone 2 (`feat/milestone-2-decorators`)**:
  - Implement `command`, `async_timer`, and `retry` in `dhaba/decorators.py`.
  - Verify with `uv run pytest tests/test_2_decorators.py`.
- **Milestone 3 (`feat/milestone-3-accounts`)**:
  - Implement `register` and `login` with Argon2id hashing and parameterized SQL in `dhaba/accounts.py`.
  - Verify with `uv run pytest tests/test_3_accounts.py`.

## Phase 2: Domain & External Integrations (Milestones 4–5)
- **Milestone 4 (`feat/milestone-4-orders`)**:
  - Implement `get_menu`, `place_order`, `orders_of`, `orders_with_status`, `set_status`, and `all_orders` generator in `dhaba/orders.py`.
  - Verify with `uv run pytest tests/test_4_orders.py`.
- **Milestone 5 (`feat/milestone-5-services`)**:
  - Implement `take_payment` (timeout + retry) and `delivery_minutes` (Open-Meteo weather with graceful fallback) in `dhaba/services.py`.
  - Verify with `uv run pytest tests/test_5_services.py`.

## Phase 3: Concurrency, Reporting & CLI (Milestones 6–7)
- **Milestone 6 (`feat/milestone-6-kitchen`)**:
  - Implement `process_order` and `process_all` with `asyncio.Semaphore` and `asyncio.TaskGroup` in `dhaba/kitchen.py`.
  - Verify with `uv run pytest tests/test_6_kitchen.py`.
- **Milestone 7 (`feat/milestone-7-report-app`)**:
  - Implement `build_report` and `save_report` in `dhaba/report.py`.
  - Implement `order`, `my-orders`, `cook`, and `report` commands in `dhaba/app.py`.
  - Verify with `uv run pytest tests/test_7_app.py` and full `uv run pytest`.

## Phase 4: Bonus Feature, README & End-to-End Verification
- **Bonus (`feat/bonus-cancel-order`)**:
  - Implement `cancel_order()` in `dhaba/orders.py` and `@command("cancel")` in `dhaba/app.py`.
  - Add unit tests in `tests/test_8_bonus.py`.
- **Polish & Verification**:
  - Update `README.md` with logo, badges/overview, setup, CLI walkthrough, and security checklist.
  - Run full test suite (`uv run pytest`), run end-to-end terminal smoke test, inspect `dhaba.log`, verify `.env` is untracked, and push final `main` to GitHub.

## Phase 5: Next Step (FastAPI + Web Frontend)
- After terminal verification is complete, build the FastAPI REST API and branded Web UI according to `DESIGN.md`.
