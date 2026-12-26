"""Web security primitives: rate limiting, login lockout, sessions, and CSRF."""
from collections import defaultdict, deque
from dataclasses import dataclass
import hmac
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


class SessionStore:
    """Server-side session store backed by cryptographically secure tokens."""

    def __init__(self, ttl_seconds: int = SESSION_TTL_SECONDS) -> None:
        self.ttl_seconds = ttl_seconds
        self._sessions: dict[str, WebSession] = {}

    def create(self, user: User | None = None) -> WebSession:
        token = secrets.token_urlsafe(32)
        csrf_token = secrets.token_urlsafe(24)
        session = WebSession(
            token=token,
            csrf_token=csrf_token,
            user=user,
            expires_at=time.monotonic() + self.ttl_seconds,
        )
        self._sessions[token] = session
        return session

    def get(self, token: str | None) -> WebSession | None:
        if not token:
            return None
        session = self._sessions.get(token)
        if session is None:
            return None
        if time.monotonic() > session.expires_at:
            self._sessions.pop(token, None)
            return None
        return session

    def rotate(self, old_token: str | None, user: User | None) -> WebSession:
        """Issue a fresh session ID on login/signup to prevent session fixation."""
        if old_token:
            self._sessions.pop(old_token, None)
        return self.create(user=user)

    def delete(self, token: str | None) -> None:
        if token:
            self._sessions.pop(token, None)

    @staticmethod
    def verify_csrf(session: WebSession | None, provided_token: str | None) -> bool:
        if session is None or not provided_token:
            return False
        return hmac.compare_digest(session.csrf_token, provided_token)

    def clear(self) -> None:
        self._sessions.clear()


rate_limiter = SlidingWindowRateLimiter()
login_lockout = LoginLockout()
session_store = SessionStore()


def reset_security_state() -> None:
    """Clear in-memory rate limits, lockouts, and sessions (used in tests)."""
    rate_limiter.clear()
    login_lockout.clear()
    session_store.clear()
