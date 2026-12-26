<p align="center">
  <img src="assets/logo.svg" alt="Dhaba Express Logo" width="480" />
</p>

# Dhaba Express

A terminal-based restaurant order management system built with Python 3.12+, `uv`, SQLite, Argon2id, `httpx2`, and `asyncio` — engineered as the clean foundation for a future FastAPI + Web Frontend application.

## Features

- **Secure Accounts**: Registration & login with **Argon2id** password hashing (`>= 8` chars), parameterized SQL queries (`?`), and uniform login failure messages to prevent username enumeration.
- **Menu & Orders**: Validated order placement (`1–20` qty), per-user order history, memory-safe streaming with `yield`, and unpaid order cancellation (`cancel <order_id>`).
- **Async Kitchen Concurrency**: Processes all waiting orders concurrently inside an `asyncio.TaskGroup`, capped by `asyncio.Semaphore(STOVES)`.
- **Resilient External Services**: Payment calls bounded by `asyncio.timeout(PAYMENT_TIMEOUT)` with automatic `@retry(times=3)` and isolated per-order failure handling; live Karachi weather via Open-Meteo (`50` min delivery when raining, `30` min otherwise, with graceful fallback).
- **Sales Reporting & Logging**: Delivered-only revenue & best-seller calculation exported to `report.json`, plus rotating file logs (`dhaba.log`).

## Project Docs

- [SPEC.md](SPEC.md) — Full technical specification
- [PLAN.md](PLAN.md) — Milestone implementation plan
- [TASKS.md](TASKS.md) — Task checklist
- [SECURITY.md](SECURITY.md) — Security architecture & threat model
- [DESIGN.md](DESIGN.md) — Brand identity & Phase 2 FastAPI + Frontend blueprint
- [AGENTS.md](AGENTS.md) — Engineering guidelines

## Quick Start

Requires **Python 3.11+** and **[uv](https://docs.astral.sh/uv/)**.

```bash
# 1. Install dependencies
uv sync

# 2. Create your local environment file (never commit .env!)
cp .env.example .env      # Windows PowerShell: copy .env.example .env

# 3. Run the interactive terminal app
uv run main.py

# OR run the secure FastAPI Web App + Branded Frontend (http://127.0.0.1:8000)
uv run web.py
```

## Web Frontend & Security Protections

Running `uv run web.py` serves a modern **Tailwind CSS** multi-page frontend backed by FastAPI ([dhaba/web.py](dhaba/web.py)):
- **`/`** ([frontend/index.html](frontend/index.html)) — Branded Landing & Interactive Dashboard (Menu, Order Filter, Live Multi-Stove Kitchen, Karachi Weather ETA, Sales Breakdown)
- **`/login`** ([frontend/login.html](frontend/login.html)) — Dedicated split-screen Sign In page with lockout countdown & anti-spam honeypot
- **`/signup`** ([frontend/signup.html](frontend/signup.html)) — Dedicated split-screen Sign Up page with live password strength meter, checklist, confirm-password match & honeypot
- **Argon2id password hashing** + **HttpOnly rotated session cookies** + **CSRF token** (`X-CSRF-Token`)
- **Sliding-window rate limiting** (`429 Too Many Requests` + `Retry-After`) + **5-attempt 60s brute-force lockout** + security headers (`CSP`, `X-Frame-Options: DENY`, `nosniff`)

## Terminal Commands

| Command | Description |
| :--- | :--- |
| `register <username>` | Create a new account (prompts securely for password) |
| `login <username>` | Log in to an existing account |
| `menu` | View all available dishes and prices (Rs) |
| `order <dish> [qty]` | Place an order (`qty` defaults to `1`, range `1–20`) |
| `my-orders` | View your own orders and their statuses |
| `cancel <order_id>` | Cancel an unpaid (`placed`) order |
| `cook` | Pay, cook (limited by `STOVES`), and deliver all waiting orders |
| `report` | Display sales summary and export `report.json` |
| `quit` | Exit Dhaba Express |

## Running Tests

```bash
uv run pytest                              # Run all 39 tests (35 core + 4 bonus)
uv run pytest tests/test_1_database.py     # Run a single milestone
```

---

*Weather data powered by [Open-Meteo.com](https://open-meteo.com/) (CC BY 4.0). Payments are simulated locally—no real money moves.*
