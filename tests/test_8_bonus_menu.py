"""Bonus tests: staff menu management (POST /menu, PATCH /menu/{dish_id}, GET /menu/all)."""

from tests.helpers import signup, staff_headers


def test_only_staff_can_manage_menu(client):
    customer = signup(client, "sara", "chai-lover-99")
    assert client.post("/menu", json={"name": "Paratha", "price": 120}, headers=customer).status_code == 403
    assert client.patch("/menu/1", json={"price": 90}, headers=customer).status_code == 403
    assert client.get("/menu/all", headers=customer).status_code == 403


def test_staff_can_create_and_list_all_dishes(client):
    staff = staff_headers(client)
    created = client.post(
        "/menu",
        json={"name": "  Chapli Kabab  ", "price": 500, "spicy": True, "available": True},
        headers=staff,
    )
    assert created.status_code == 201
    dish = created.json()
    assert dish["name"] == "Chapli Kabab"
    assert dish["price"] == 500
    assert dish["spicy"] is True
    assert dish["available"] is True

    public_names = {d["name"] for d in client.get("/menu").json()}
    assert "Chapli Kabab" in public_names

    all_dishes = client.get("/menu/all", headers=staff).json()
    assert any(d["name"] == "Nihari" and d["available"] is False for d in all_dishes)


def test_staff_cannot_create_duplicate_dish(client):
    staff = staff_headers(client)
    dup = client.post("/menu", json={"name": "Chai", "price": 100}, headers=staff)
    assert dup.status_code == 409


def test_staff_can_update_price_and_availability(client):
    staff = staff_headers(client)
    all_dishes = client.get("/menu/all", headers=staff).json()
    nihari = next(d for d in all_dishes if d["name"] == "Nihari")

    updated = client.patch(
        f"/menu/{nihari['id']}",
        json={"available": True, "price": 650},
        headers=staff,
    )
    assert updated.status_code == 200
    body = updated.json()
    assert body["available"] is True
    assert body["price"] == 650

    public_menu = client.get("/menu").json()
    assert any(d["name"] == "Nihari" and d["price"] == 650 for d in public_menu)


def test_update_missing_dish_is_404(client):
    staff = staff_headers(client)
    assert client.patch("/menu/9999", json={"price": 200}, headers=staff).status_code == 404
