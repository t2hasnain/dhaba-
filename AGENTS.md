# AGENTS.md — Dhaba Express Engineering Guidelines

This repository implements **Dhaba Express**, a terminal-first restaurant order system built with Python 3.12+ and `uv`, designed as the clean foundation for a future FastAPI backend and web frontend.

## Core Principles

1. **Follow the Specification**: All behavior must satisfy `SPEC.md` and pass the 35 milestone tests in `tests/` plus bonus tests.
2. **Never Leak Secrets**:
   - `.env`, `*.db`, `*.log`, and `report.json` are gitignored and must **never** be committed.
   - Never log passwords, password hashes, tokens, or API keys.
3. **Security First**:
   - Hash all passwords with **Argon2id** (`argon2-cffi`).
   - Always use parameterized SQL queries (`?` placeholders); never interpolate user input into SQL strings.
   - Return the **exact same error** (`LoginFailed`) for unknown usernames and wrong passwords to prevent username enumeration.
   - Validate all user inputs (`dish`, `quantity`, `password` length, `order_id`) before touching the database.
   - Never use `eval()`, `exec()`, `pickle`, or `random` for security-sensitive codes.
4. **Async & Concurrency Discipline**:
   - Never block the asyncio event loop: offload blocking calls (`getpass`, `input`, Argon2 hashing) with `asyncio.to_thread()`.
   - Limit kitchen concurrency with `asyncio.Semaphore(config.STOVES)`.
   - Bound external calls with `asyncio.timeout(config.PAYMENT_TIMEOUT)` and retry transient payment failures via `@retry`.
   - Use `asyncio.TaskGroup` for structured concurrency in `process_all()`.
   - Catch `PaymentFailed` per order inside `process_order()` so one failed payment never cancels other orders.
5. **Clean Resource Management**:
   - Always use `with connect() as db:` for SQLite access (commit on success, rollback on error, always close).
   - Use `yield` in `all_orders()` to stream rows without loading an entire table into memory.
6. **Git Workflow**:
   - Work in small, logical feature branches (`feat/milestone-*`, `feat/docs-and-branding`, `feat/bonus-*`).
   - Run `uv run pytest` before every commit.
   - Merge verified branches cleanly into `main` and push to `origin`.
