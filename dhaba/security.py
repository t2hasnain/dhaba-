"""Web security primitives: rate limiting, login lockout, sessions, and CSRF."""
import base64
from collections import defaultdict, deque
from dataclasses import dataclass
import hashlib
import hmac
import json
import os
import secrets
import time

from dhaba.models import User

MAX_FAILED_LOGINS = 5
LOCKOUT_SECONDS = 60
SESSION_TTL_SECONDS = 3600


class SlidingWindowRateLimiter:
    """In-memory per-key sliding-window rate limiter to stop spam and abuse."""

    def __init__(self) -> None:
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    def check(self, key: str, limit: int, window_seconds: int) -> int | None:
        """Record a hit. Return retry-after seconds if over limit, else None."""
        now = time.monotonic()
        bucket = self._hits[key]
        cutoff = now - window_seconds
        while bucket and bucket[0] <= cutoff:
            bucket.popleft()
        if len(bucket) >= limit:
            retry_after = max(1, int(bucket[0] + window_seconds - now) + 1)
            return retry_after
        bucket.append(now)
        return None

    def clear(self) -> None:
        self._hits.clear()


class LoginLockout:
    """Lock an account for 60 seconds after 5 consecutive wrong passwords."""

    def __init__(
        self,
        max_attempts: int = MAX_FAILED_LOGINS,
        lockout_seconds: int = LOCKOUT_SECONDS,
    ) -> None:
        self.max_attempts = max_attempts
        self.lockout_seconds = lockout_seconds
        self._failures: dict[str, int] = defaultdict(int)
        self._locked_until: dict[str, float] = {}

    def remaining_lockout(self, key: str) -> int:
        until = self._locked_until.get(key, 0.0)
        remaining = until - time.monotonic()
        if remaining > 0:
            return int(remaining) + 1
        if key in self._locked_until:
            del self._locked_until[key]
            self._failures[key] = 0
        return 0

    def record_failure(self, key: str) -> int:
        """Record a failed login. Returns lockout seconds if newly locked, else 0."""
        self._failures[key] += 1
        if self._failures[key] >= self.max_attempts:
            self._locked_until[key] = time.monotonic() + self.lockout_seconds
            return self.lockout_seconds
        return 0

    def record_success(self, key: str) -> None:
        self._failures.pop(key, None)
        self._locked_until.pop(key, None)

    def clear(self) -> None:
        self._failures.clear()
        self._locked_until.clear()


@dataclass
class WebSession:
    token: str
    csrf_token: str
    user: User | None
    expires_at: float


def _session_secret() -> bytes:
    configured = os.getenv("SESSION_SECRET")
    if configured:
        return configured.encode("utf-8")
    # On Vercel, derive a stable key from platform env if SESSION_SECRET isn't set yet
    vercel_seed = os.getenv("VERCEL_PROJECT_ID") or os.getenv("VERCEL_URL")
    if vercel_seed:
        return hashlib.sha256(f"dhaba:{vercel_seed}".encode("utf-8")).digest()
    return _FALLBACK_SECRET


_FALLBACK_SECRET = secrets.token_bytes(32)


def _b64e(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _b64d(encoded: str) -> bytes:
    padding = "=" * (-len(encoded) % 4)
    return base64.urlsafe_b64decode(encoded + padding)


class SessionStore:
    """Stateless HMAC-signed sessions so logins & CSRF survive across serverless instances."""

    def __init__(self, ttl_seconds: int = SESSION_TTL_SECONDS) -> None:
        self.ttl_seconds = ttl_seconds
        self._revoked: set[str] = set()

    def _sign(self, payload_b64: str) -> str:
        digest = hmac.new(
            _session_secret(), payload_b64.encode("ascii"), hashlib.sha256
        ).digest()
        return _b64e(digest)

    def create(self, user: User | None = None) -> WebSession:
        csrf_token = secrets.token_urlsafe(24)
        exp = time.time() + self.ttl_seconds
        payload = {
            "jti": secrets.token_urlsafe(12),
            "csrf": csrf_token,
            "exp": exp,
            "user": {"id": user.id, "username": user.username} if user else None,
        }
        payload_b64 = _b64e(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
        token = f"{payload_b64}.{self._sign(payload_b64)}"
        return WebSession(
            token=token,
            csrf_token=csrf_token,
            user=user,
            expires_at=exp,
        )

    def get(self, token: str | None) -> WebSession | None:
        if not token or token in self._revoked or "." not in token:
            return None
        try:
            payload_b64, provided_sig = token.split(".", 1)
            expected_sig = self._sign(payload_b64)
            if not hmac.compare_digest(expected_sig, provided_sig):
                return None
            data = json.loads(_b64d(payload_b64).decode("utf-8"))
        except Exception:
            return None
        exp = float(data.get("exp", 0))
        if time.time() > exp:
            return None
        raw_user = data.get("user")
        user = (
            User(id=int(raw_user["id"]), username=str(raw_user["username"]))
            if raw_user
            else None
        )
        return WebSession(
            token=token,
            csrf_token=str(data.get("csrf", "")),
            user=user,
            expires_at=exp,
        )

    def rotate(self, old_token: str | None, user: User | None) -> WebSession:
        """Issue a fresh signed session on login/signup to prevent session fixation."""
        if old_token:
            self._revoked.add(old_token)
        return self.create(user=user)

    def delete(self, token: str | None) -> None:
        if token:
            self._revoked.add(token)

    @staticmethod
    def verify_csrf(session: WebSession | None, provided_token: str | None) -> bool:
        if session is None or not provided_token:
            return False
        return hmac.compare_digest(session.csrf_token, provided_token)

    def clear(self) -> None:
        self._revoked.clear()


rate_limiter = SlidingWindowRateLimiter()
login_lockout = LoginLockout()
session_store = SessionStore()


def reset_security_state() -> None:
    """Clear in-memory rate limits, lockouts, and sessions (used in tests)."""
    rate_limiter.clear()
    login_lockout.clear()
    session_store.clear()
