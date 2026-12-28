"""End-to-end tests covering both main flows: Admin (staff) and Customer."""

from tests.helpers import ADDRESS, signup, staff_headers


def test_full_customer_and_admin_lifecycle(client):
    # 1. Admin (staff) logs in and adds a new dish + re-enables Nihari
    admin = staff_headers(client)
    me_admin = client.get("/auth/me", headers=admin)
    assert me_admin.status_code == 200
    assert me_admin.json()["role"] == "staff"

    added = client.post(
        "/menu",
        json={"name": "Pulao", "price": 300, "spicy": False, "available": True},
        headers=admin,
    )
    assert added.status_code == 201
    pulao_id = added.json()["id"]

    # 2. Customer signs up, verifies they cannot hit admin endpoints (403)
    customer = signup(client, "ali_e2e", "strong-pass-99")
    assert client.post("/kitchen/cook", headers=customer).status_code == 403
    assert client.get("/reports/sales", headers=customer).status_code == 403
    assert client.get("/menu/all", headers=customer).status_code == 403
    assert client.post("/menu", json={"name": "Hack", "price": 1}, headers=customer).status_code == 403

    # 3. Customer sees Pulao on public menu and places an order
    menu_names = {d["name"] for d in client.get("/menu").json()}
    assert "Pulao" in menu_names

    placed = client.post(
        "/orders",
        json={"items": [{"dish_id": pulao_id, "quantity": 2}], "address": ADDRESS, "note": "Extra raita"},
        headers=customer,
    )
    assert placed.status_code == 201
    order = placed.json()
    assert order["total"] == 600
    assert order["status"] == "placed"
    assert order["item_count"] == 2

    # 4. Admin starts cooking -> 202 Accepted -> order becomes delivered
    cook = client.post("/kitchen/cook", headers=admin)
    assert cook.status_code == 202
    assert cook.json()["waiting"] == 1

    # 5. Customer checks updated order status & Admin checks sales report
    updated = client.get(f"/orders/{order['id']}", headers=customer).json()
    assert updated["status"] == "delivered"
    assert updated["delivery_minutes"] == 30

    report = client.get("/reports/sales", headers=admin).json()
    assert report["orders"] == 1
    assert report["revenue"] == 600
    assert report["best_seller"] == "Pulao"
    assert report["by_status"] == {"delivered": 1}

    # 6. Admin marks Pulao sold out -> customer can no longer order it
    toggled = client.patch(f"/menu/{pulao_id}", json={"available": False}, headers=admin)
    assert toggled.status_code == 200
    assert toggled.json()["available"] is False
    refused = client.post(
        "/orders",
        json={"items": [{"dish_id": pulao_id, "quantity": 1}], "address": ADDRESS},
        headers=customer,
    )
    assert refused.status_code == 400
