import asyncio

import pytest

from dhaba import accounts, app, orders
from dhaba.errors import BadOrder


def send(session, line):
    return asyncio.run(app.handle(session, line))


def test_user_can_cancel_placed_order():
    sara = accounts.register("sara", "chai-lover-99")
    order = orders.place_order(sara, "biryani", 2)
    cancelled = orders.cancel_order(sara, order.id)
    assert cancelled.status == "cancelled"
    assert orders.orders_of(sara)[0].status == "cancelled"


def test_cannot_cancel_paid_or_delivered_order():
    sara = accounts.register("sara", "chai-lover-99")
    order = orders.place_order(sara, "karahi")
    orders.set_status(order, "paid")
    with pytest.raises(BadOrder):
        orders.cancel_order(sara, order.id)


def test_cannot_cancel_another_users_order():
    sara = accounts.register("sara", "chai-lover-99")
    ali = accounts.register("ali", "naan-lover-99")
    order = orders.place_order(sara, "chai")
    with pytest.raises(BadOrder):
        orders.cancel_order(ali, order.id)


def test_cancel_command_from_terminal():
    session = app.Session()
    session.user = accounts.register("sara", "chai-lover-99")
    order = orders.place_order(session.user, "chai", 2)
    assert "cancelled" in send(session, f"cancel {order.id}")
    assert "Sorry:" in send(session, "cancel abc")
