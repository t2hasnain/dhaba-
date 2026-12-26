import pytest
from fastapi.testclient import TestClient

from dhaba import kitchen, services
from dhaba.security import reset_security_state
from dhaba.web import app


@pytest.fixture(autouse=True)
def clean_security():
    reset_security_state()


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


def _csrf(client: TestClient) -> str:
    res = client.get("/api/csrf")
    assert res.status_code == 200
    return res.json()["csrf_token"]


def test_frontend_and_security_headers(client):
    for path, expected in [
        ("/", "Dhaba Express"),
        ("/login", "Sign in"),
        ("/signup", "Create account"),
    ]:
        res = client.get(path)
        assert res.status_code == 200
        assert expected in res.text
        assert "cdn.tailwindcss.com" in res.text
        assert res.headers["X-Content-Type-Options"] == "nosniff"
        assert res.headers["X-Frame-Options"] == "DENY"
        assert "default-src 'self'" in res.headers["Content-Security-Policy"]

    js = client.get("/static/app.js")
    assert js.status_code == 200
    assert "DhabaClient" in js.text

    logo = client.get("/assets/logo.svg")
    assert logo.status_code == 200
    assert "<svg" in logo.text


def test_csrf_is_enforced_on_post(client):
    _csrf(client)
    res = client.post(
        "/api/auth/register",
        json={"username": "sara_1", "password": "chai-lover-99"},
    )
    assert res.status_code == 403


def test_honeypot_blocks_spam_bots(client):
    token = _csrf(client)
    res = client.post(
        "/api/auth/register",
        headers={"X-CSRF-Token": token},
        json={
            "username": "bot_user",
            "password": "chai-lover-99",
            "website": "https://spam.example",
        },
    )
    assert res.status_code == 400
    assert "anti-spam" in res.json()["detail"].lower()


def test_xss_username_is_rejected(client):
    token = _csrf(client)
    res = client.post(
        "/api/auth/register",
        headers={"X-CSRF-Token": token},
        json={"username": "<script>alert(1)</script>", "password": "chai-lover-99"},
    )
    assert res.status_code == 422


def test_five_wrong_passwords_locks_account(client):
    token = _csrf(client)
    reg = client.post(
        "/api/auth/register",
        headers={"X-CSRF-Token": token},
        json={"username": "sara", "password": "chai-lover-99"},
    )
    assert reg.status_code == 200
    token = reg.json()["csrf_token"]

    logout = client.post("/api/auth/logout", headers={"X-CSRF-Token": token})
    token = logout.json()["csrf_token"]

    for attempt in range(4):
        bad = client.post(
            "/api/auth/login",
            headers={"X-CSRF-Token": token},
            json={"username": "sara", "password": "wrong-password"},
        )
        assert bad.status_code == 401

    # 5th wrong attempt triggers 60-second lockout (429)
    fifth = client.post(
        "/api/auth/login",
        headers={"X-CSRF-Token": token},
        json={"username": "sara", "password": "wrong-password"},
    )
    assert fifth.status_code == 429
    assert "Retry-After" in fifth.headers

    # Even the correct password is blocked while locked
    still_locked = client.post(
        "/api/auth/login",
        headers={"X-CSRF-Token": token},
        json={"username": "sara", "password": "chai-lover-99"},
    )
    assert still_locked.status_code == 429


def test_register_rate_limit_blocks_spam(client):
    token = _csrf(client)
    for i in range(5):
        res = client.post(
            "/api/auth/register",
            headers={"X-CSRF-Token": token},
            json={"username": f"user_{i}", "password": "chai-lover-99"},
        )
        assert res.status_code == 200
        token = res.json()["csrf_token"]

    blocked = client.post(
        "/api/auth/register",
        headers={"X-CSRF-Token": token},
        json={"username": "user_spam", "password": "chai-lover-99"},
    )
    assert blocked.status_code == 429
    assert "Retry-After" in blocked.headers


def test_full_web_order_cancel_cook_report_flow(client, monkeypatch):
    async def fast_payment(order):
        return None

    async def sunny_weather(_client):
        return 30

    monkeypatch.setattr(services, "call_payment_company", fast_payment)
    monkeypatch.setattr(kitchen, "delivery_minutes", sunny_weather)

    token = _csrf(client)
    reg = client.post(
        "/api/auth/register",
        headers={"X-CSRF-Token": token},
        json={"username": "hasnain", "password": "chai-lover-99"},
    )
    assert reg.status_code == 200
    token = reg.json()["csrf_token"]

    o1 = client.post(
        "/api/orders",
        headers={"X-CSRF-Token": token},
        json={"dish": "chai", "quantity": 2},
    )
    assert o1.status_code == 200
    assert o1.json()["order"]["total"] == 160

    o2 = client.post(
        "/api/orders",
        headers={"X-CSRF-Token": token},
        json={"dish": "naan", "quantity": 1},
    )
    o2_id = o2.json()["order"]["id"]

    cancelled = client.post(
        f"/api/orders/{o2_id}/cancel",
        headers={"X-CSRF-Token": token},
    )
    assert cancelled.status_code == 200
    assert cancelled.json()["order"]["status"] == "cancelled"

    cooked = client.post("/api/kitchen/cook", headers={"X-CSRF-Token": token})
    assert cooked.status_code == 200
    assert cooked.json()["delivery_minutes"] == 30
    assert cooked.json()["processed"][0]["status"] == "delivered"

    rep = client.get("/api/reports/summary")
    assert rep.status_code == 200
    assert rep.json()["revenue"] == 160
    assert rep.json()["best_seller"] == "chai"
