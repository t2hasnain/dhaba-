# SECURITY.md — Dhaba Express Security Architecture & Checklist

## Threat Model & Controls

| Risk | Mitigation in Dhaba Express | File(s) |
| :--- | :--- | :--- |
| **Credential / Secret Leakage** | All config lives in `.env`, which is listed in `.gitignore`. Only `.env.example` (no secrets) is committed. | `.gitignore`, `dhaba/config.py` |
| **Plaintext Password Storage** | Passwords are hashed with **Argon2id** (`argon2-cffi`) before saving to SQLite. Minimum password length is 8 characters. | `dhaba/accounts.py` |
| **Username Enumeration** | `login()` raises the exact same `LoginFailed("Wrong username or password")` error whether the username does not exist or the password is wrong. | `dhaba/accounts.py`, `dhaba/errors.py` |
| **SQL Injection** | Every SQL query uses `?` parameterized placeholders—never f-strings or string concatenation. | `dhaba/accounts.py`, `dhaba/orders.py` |
| **Broken Access Control (IDOR)** | `orders_of(user)` and `cancel_order(user, order_id)` filter strictly by `user.id`. Unauthenticated users are blocked by `session.require_user()`. | `dhaba/orders.py`, `dhaba/app.py` |
| **Sensitive Data in Logs** | Log messages record order IDs, statuses, and usernames—never passwords, hashes, or secrets. | `dhaba/logs.py`, `dhaba/accounts.py` |
| **Unbounded External Waits / DoS** | Payment calls are bounded by `asyncio.timeout(config.PAYMENT_TIMEOUT)` with max 3 retries; weather API uses a 5s client timeout with graceful fallback; kitchen concurrency is capped via `asyncio.Semaphore(config.STOVES)`. | `dhaba/services.py`, `dhaba/kitchen.py` |
| **Code Injection / Unsafe Deserialization** | No `eval()`, `exec()`, or `pickle`. All data interchange uses `json` and validated integers/strings. | `dhaba/report.py`, `dhaba/app.py` |
| **Event Loop Blocking** | Slow password hashing (`argon2`) and terminal I/O (`getpass`, `input`) run via `asyncio.to_thread()`. | `dhaba/app.py`, `dhaba/web.py` |
| **Brute-Force Password Attacks** | Accounts lock for **60 seconds** after **5 failed login attempts**, returning `429 Too Many Requests` with `Retry-After`. | `dhaba/security.py`, `dhaba/web.py` |
| **Signup / Order Spam & Abuse** | Sliding-window per-IP rate limits (`5/min` register, `10/min` login, `15/min` orders, `6/min` cook) + hidden honeypot field (`website`) that traps spam bots. | `dhaba/security.py`, `dhaba/web.py`, `frontend/index.html` |
| **CSRF & Session Fixation** | Cryptographic `HttpOnly`, `SameSite=Lax` session cookies rotated on login/signup + per-session `X-CSRF-Token` verified via `hmac.compare_digest`. | `dhaba/security.py`, `dhaba/web.py` |
| **XSS & Clickjacking** | Strict username regex (`^[a-zA-Z0-9_-]{3,24}$`), DOM rendering exclusively via `textContent` (no `innerHTML`), `CSP`, `X-Frame-Options: DENY`, and `X-Content-Type-Options: nosniff`. | `dhaba/web.py`, `frontend/index.html` |

## Pre-Push Security Verification Checklist

- [ ] `git ls-files` confirms `.env`, `*.db`, `*.log`, and `report.json` are **not** tracked.
- [ ] `test_password_is_not_stored`, `test_wrong_password_and_unknown_user_look_the_same`, and `test_sql_injection_does_not_work` all pass.
- [ ] No hardcoded API keys or secrets appear anywhere in `dhaba/`.
