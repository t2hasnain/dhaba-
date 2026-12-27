"""FastAPI web backend for Dhaba Express with anti-spam, rate limiting, and CSRF."""
import asyncio
from contextlib import asynccontextmanager
from dataclasses import asdict
import logging
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field

from dhaba import accounts, config, orders
from dhaba.database import create_tables
from dhaba.errors import (
    BadOrder,
    DhabaError,
    LoginFailed,
    LoginRequired,
    UsernameTaken,
)
from dhaba.kitchen import process_all
from dhaba.logs import setup_logging
from dhaba.report import build_report, save_report
from dhaba.security import (
    WebSession,
    login_lockout,
    rate_limiter,
    session_store,
)

logger = logging.getLogger(__name__)

ROOT_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = ROOT_DIR / "frontend"
FRONTEND_HTML = FRONTEND_DIR / "index.html"
LOGIN_HTML = FRONTEND_DIR / "login.html"
SIGNUP_HTML = FRONTEND_DIR / "signup.html"
APP_JS = FRONTEND_DIR / "app.js"
LOGO_SVG = ROOT_DIR / "assets" / "logo.svg"
SESSION_COOKIE = "dhaba_session"


@asynccontextmanager
async def lifespan(_app: FastAPI):
    setup_logging()
    create_tables()
    yield


app = FastAPI(title="Dhaba Express API", version="1.0.0", lifespan=lifespan)


class AuthRequest(BaseModel):
    username: str = Field(
        min_length=3,
        max_length=24,
        pattern=r"^[a-zA-Z0-9_-]+$",
        description="3-24 letters, numbers, underscores or hyphens",
    )
    password: str = Field(min_length=8, max_length=128)
    website: str = Field(default="", description="Anti-spam honeypot field")


class OrderRequest(BaseModel):
    dish: str = Field(min_length=1, max_length=40)
    quantity: int = Field(default=1, ge=1, le=20)


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline' https://cdn.tailwindcss.com https://unpkg.com; "
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
        "font-src 'self' https://fonts.gstatic.com; "
        "img-src 'self' data:; "
        "frame-ancestors 'none'; "
        "base-uri 'self'"
    )
    return response


@app.exception_handler(DhabaError)
async def dhaba_error_handler(_request: Request, exc: DhabaError):
    if isinstance(exc, UsernameTaken):
        status = 409
    elif isinstance(exc, (LoginFailed, LoginRequired)):
        status = 401
    elif isinstance(exc, BadOrder):
        status = 400
    else:
        status = 400
    return JSONResponse(status_code=status, content={"detail": str(exc)})


def _client_ip(request: Request) -> str:
    return request.client.host if request.client else "unknown"


def _enforce_rate_limit(request: Request, action: str, limit: int, window: int) -> None:
    key = f"{action}:{_client_ip(request)}"
    retry_after = rate_limiter.check(key, limit=limit, window_seconds=window)
    if retry_after is not None:
        logger.warning("Rate limit exceeded for %s", key)
        raise HTTPException(
            status_code=429,
            detail=f"Too many requests. Please wait {retry_after} seconds and try again.",
            headers={"Retry-After": str(retry_after)},
        )


def _check_honeypot(website: str, request: Request) -> None:
    if website.strip():
        logger.warning("Spam honeypot triggered from %s", _client_ip(request))
        raise HTTPException(
            status_code=400,
            detail="Submission rejected by anti-spam protection.",
        )


def _set_session_cookie(response: Response, session: WebSession) -> None:
    response.set_cookie(
        key=SESSION_COOKIE,
        value=session.token,
        httponly=True,
        samesite="lax",
        secure=False,  # Set True behind HTTPS in production
        max_age=session_store.ttl_seconds,
        path="/",
    )


def _get_session(request: Request) -> WebSession | None:
    return session_store.get(request.cookies.get(SESSION_COOKIE))


def _require_csrf(request: Request) -> WebSession:
    session = _get_session(request)
    provided = request.headers.get("X-CSRF-Token")
    if not session_store.verify_csrf(session, provided):
        raise HTTPException(
            status_code=403,
            detail="Invalid or missing CSRF token. Refresh the page and try again.",
        )
    assert session is not None
    return session


def _require_auth(request: Request) -> WebSession:
    session = _require_csrf(request)
    if session.user is None:
        raise LoginRequired()
    return session


@app.get("/", include_in_schema=False)
async def serve_frontend():
    return FileResponse(FRONTEND_HTML)


@app.get("/login", include_in_schema=False)
async def serve_login():
    return FileResponse(LOGIN_HTML)


@app.get("/signup", include_in_schema=False)
async def serve_signup():
    return FileResponse(SIGNUP_HTML)


@app.get("/static/app.js", include_in_schema=False)
async def serve_app_js():
    return FileResponse(APP_JS, media_type="application/javascript")


@app.get("/assets/logo.svg", include_in_schema=False)
async def serve_logo():
    return FileResponse(LOGO_SVG, media_type="image/svg+xml")


@app.get("/api/csrf")
async def get_csrf_and_session(request: Request, response: Response):
    """Ensure the browser has a valid session + CSRF token."""
    session = _get_session(request)
    if session is None:
        session = session_store.create(user=None)
        _set_session_cookie(response, session)
    return {
        "csrf_token": session.csrf_token,
        "user": asdict(session.user) if session.user else None,
        "security": {
            "stoves": config.STOVES,
            "payment_timeout": config.PAYMENT_TIMEOUT,
            "max_failed_logins": login_lockout.max_attempts,
            "lockout_seconds": login_lockout.lockout_seconds,
        },
    }


@app.post("/api/auth/register")
async def api_register(payload: AuthRequest, request: Request, response: Response):
    _require_csrf(request)
    _check_honeypot(payload.website, request)
    _enforce_rate_limit(request, action="register", limit=5, window=60)

    user = await asyncio.to_thread(accounts.register, payload.username, payload.password)
    new_session = session_store.rotate(request.cookies.get(SESSION_COOKIE), user=user)
    _set_session_cookie(response, new_session)
    return {
        "message": f"Welcome, {user.username}!",
        "user": asdict(user),
        "csrf_token": new_session.csrf_token,
    }


@app.post("/api/auth/login")
async def api_login(payload: AuthRequest, request: Request, response: Response):
    _require_csrf(request)
    _check_honeypot(payload.website, request)
    _enforce_rate_limit(request, action="login", limit=10, window=60)

    lock_key = payload.username.lower()
    remaining = login_lockout.remaining_lockout(lock_key)
    if remaining > 0:
        raise HTTPException(
            status_code=429,
            detail=f"Account temporarily locked after too many failed attempts. Try again in {remaining}s.",
            headers={"Retry-After": str(remaining)},
        )

    try:
        user = await asyncio.to_thread(accounts.login, payload.username, payload.password)
    except LoginFailed:
        locked_for = login_lockout.record_failure(lock_key)
        if locked_for > 0:
            logger.warning("Account locked for %ds: %s", locked_for, lock_key)
            raise HTTPException(
                status_code=429,
                detail=f"Too many wrong passwords. Account locked for {locked_for} seconds.",
                headers={"Retry-After": str(locked_for)},
            )
        raise

    login_lockout.record_success(lock_key)
    new_session = session_store.rotate(request.cookies.get(SESSION_COOKIE), user=user)
    _set_session_cookie(response, new_session)
    return {
        "message": f"Welcome back, {user.username}!",
        "user": asdict(user),
        "csrf_token": new_session.csrf_token,
    }


@app.post("/api/auth/logout")
async def api_logout(request: Request, response: Response):
    _require_csrf(request)
    session_store.delete(request.cookies.get(SESSION_COOKIE))
    fresh = session_store.create(user=None)
    _set_session_cookie(response, fresh)
    return {"message": "Logged out safely.", "csrf_token": fresh.csrf_token}


@app.get("/api/menu")
async def api_menu():
    dishes = [asdict(d) for d in orders.get_menu().values()]
    return {"menu": dishes}


@app.get("/api/orders/me")
async def api_my_orders(request: Request):
    session = _get_session(request)
    if session is None or session.user is None:
        raise LoginRequired()
    return {"orders": [asdict(o) for o in orders.orders_of(session.user)]}


@app.post("/api/orders")
async def api_place_order(payload: OrderRequest, request: Request):
    session = _require_auth(request)
    _enforce_rate_limit(request, action="order", limit=15, window=60)
    assert session.user is not None
    new_order = orders.place_order(session.user, payload.dish, payload.quantity)
    return {"order": asdict(new_order)}


@app.post("/api/orders/{order_id}/cancel")
async def api_cancel_order(order_id: int, request: Request):
    session = _require_auth(request)
    _enforce_rate_limit(request, action="cancel", limit=15, window=60)
    assert session.user is not None
    cancelled = orders.cancel_order(session.user, order_id)
    return {"order": asdict(cancelled)}


@app.post("/api/kitchen/cook")
async def api_cook(request: Request):
    _require_auth(request)
    _enforce_rate_limit(request, action="cook", limit=6, window=60)
    processed, minutes = await process_all()
    return {
        "processed": [asdict(o) for o in processed],
        "delivery_minutes": minutes,
    }


@app.get("/api/reports/summary")
async def api_report(request: Request):
    session = _get_session(request)
    if session is None or session.user is None:
        raise LoginRequired()
    summary = build_report(orders.all_orders())
    save_report(summary, path=config.REPORT_FILE)
    return summary
