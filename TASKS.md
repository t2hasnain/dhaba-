# TASKS.md — Dhaba Express Task Tracker

## Phase 0: Setup, Specs & Branding
- [x] Verify `uv` environment (`uv sync`) and local `.env`
- [x] Initialize Git repo and connect remote `https://github.com/t2hasnain/dhaba-.git`
- [x] Create `AGENTS.md`, `SPEC.md`, `PLAN.md`, `TASKS.md`, `SECURITY.md`, `DESIGN.md`
- [x] Create brand logo (`assets/logo.svg`)
- [x] Commit and push Phase 0 to GitHub

## Phase 1: Milestones 1–3
- [x] **Milestone 1**: Implement `connect()` in `dhaba/database.py` & pass `tests/test_1_database.py` (4 tests)
- [x] **Milestone 2**: Implement `@command`, `@async_timer`, `@retry` in `dhaba/decorators.py` & pass `tests/test_2_decorators.py` (5 tests)
- [x] **Milestone 3**: Implement `register()` and `login()` in `dhaba/accounts.py` & pass `tests/test_3_accounts.py` (6 tests)
- [x] Commit & push Milestones 1–3

## Phase 2: Milestones 4–5
- [x] **Milestone 4**: Implement menu & order functions + `all_orders()` generator in `dhaba/orders.py` & pass `tests/test_4_orders.py` (7 tests)
- [x] **Milestone 5**: Implement `take_payment()` and `delivery_minutes()` in `dhaba/services.py` & pass `tests/test_5_services.py` (6 tests)
- [x] Commit & push Milestones 4–5

## Phase 3: Milestones 6–7
- [x] **Milestone 6**: Implement `process_order()` and `process_all()` in `dhaba/kitchen.py` & pass `tests/test_6_kitchen.py` (3 tests)
- [x] **Milestone 7**: Implement `build_report()`, `save_report()` in `dhaba/report.py` and CLI commands in `dhaba/app.py` & pass `tests/test_7_app.py` (4 tests)
- [x] Commit & push Milestones 6–7

## Phase 4: Bonus, Docs & Final Verification
- [x] **Bonus (+10)**: Implement `cancel` command for unpaid (`placed`) orders + `tests/test_8_bonus.py` (4 tests)
- [x] Update `README.md` with logo, full usage guide, architecture, and security summary
- [x] Run full test suite (`uv run pytest`) — all 39 tests passing
- [x] Run end-to-end terminal smoke test & verify `dhaba.log`
- [x] Confirm `.env` is NOT tracked in Git (`git ls-files`)
- [x] Final merge to `main` and push to `origin`
