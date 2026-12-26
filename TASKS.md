# TASKS.md — Dhaba Express Task Tracker

## Phase 0: Setup, Specs & Branding
- [x] Verify `uv` environment (`uv sync`) and local `.env`
- [ ] Initialize Git repo and connect remote `https://github.com/t2hasnain/dhaba-.git`
- [ ] Create `AGENTS.md`, `SPEC.md`, `PLAN.md`, `TASKS.md`, `SECURITY.md`, `DESIGN.md`
- [ ] Generate brand logo (`assets/logo.png`)
- [ ] Commit and push Phase 0 to GitHub

## Phase 1: Milestones 1–3
- [ ] **Milestone 1**: Implement `connect()` in `dhaba/database.py` & pass `tests/test_1_database.py` (4 tests)
- [ ] **Milestone 2**: Implement `@command`, `@async_timer`, `@retry` in `dhaba/decorators.py` & pass `tests/test_2_decorators.py` (5 tests)
- [ ] **Milestone 3**: Implement `register()` and `login()` in `dhaba/accounts.py` & pass `tests/test_3_accounts.py` (6 tests)
- [ ] Commit & push Milestones 1–3

## Phase 2: Milestones 4–5
- [ ] **Milestone 4**: Implement menu & order functions + `all_orders()` generator in `dhaba/orders.py` & pass `tests/test_4_orders.py` (7 tests)
- [ ] **Milestone 5**: Implement `take_payment()` and `delivery_minutes()` in `dhaba/services.py` & pass `tests/test_5_services.py` (6 tests)
- [ ] Commit & push Milestones 4–5

## Phase 3: Milestones 6–7
- [ ] **Milestone 6**: Implement `process_order()` and `process_all()` in `dhaba/kitchen.py` & pass `tests/test_6_kitchen.py` (3 tests)
- [ ] **Milestone 7**: Implement `build_report()`, `save_report()` in `dhaba/report.py` and CLI commands in `dhaba/app.py` & pass `tests/test_7_app.py` (4 tests)
- [ ] Commit & push Milestones 6–7

## Phase 4: Bonus, Docs & Final Verification
- [ ] **Bonus (+10)**: Implement `cancel` command for unpaid (`placed`) orders + `tests/test_8_bonus.py`
- [ ] Update `README.md` with logo, full usage guide, architecture, and security summary
- [ ] Run full test suite (`uv run pytest`) — all 35+ tests passing
- [ ] Run end-to-end terminal smoke test (`uv run main.py`) & verify `dhaba.log`
- [ ] Confirm `.env` is NOT tracked in Git (`git ls-files`)
- [ ] Final merge to `main` and push to `origin`
