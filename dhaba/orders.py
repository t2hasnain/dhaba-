"""Read the menu, place orders and change their status."""
import logging
from collections.abc import Iterator

from dhaba.database import connect
from dhaba.errors import BadOrder
from dhaba.models import Dish, Order, User

logger = logging.getLogger(__name__)


def _row_to_order(row) -> Order:
    return Order(
        id=row["id"],
        user_id=row["user_id"],
        dish=row["dish"],
        quantity=row["quantity"],
        total=row["total"],
        status=row["status"],
    )


def get_menu() -> dict[str, Dish]:
    with connect() as db:
        rows = db.execute("SELECT name, price, cook_seconds FROM menu").fetchall()
    return {
        row["name"]: Dish(row["name"], row["price"], row["cook_seconds"])
        for row in rows
    }


def place_order(user: User, dish_name: str, quantity: int = 1) -> Order:
    menu = get_menu()
    if dish_name not in menu:
        raise BadOrder(f"We do not sell {dish_name}")
    if not 1 <= quantity <= 20:
        raise BadOrder("Quantity must be from 1 to 20")
    total = menu[dish_name].price * quantity
    with connect() as db:
        cursor = db.execute(
            "INSERT INTO orders (user_id, dish, quantity, total) VALUES (?, ?, ?, ?)",
            (user.id, dish_name, quantity, total),
        )
        order_id = cursor.lastrowid
    order = Order(
        id=order_id,
        user_id=user.id,
        dish=dish_name,
        quantity=quantity,
        total=total,
        status="placed",
    )
    logger.info(
        "Order %d placed by %s: %dx %s (Rs %d)",
        order.id,
        user.username,
        quantity,
        dish_name,
        total,
    )
    return order


def orders_of(user: User) -> list[Order]:
    """Only this user's orders. Never show someone else's."""
    with connect() as db:
        rows = db.execute(
            "SELECT id, user_id, dish, quantity, total, status FROM orders WHERE user_id = ? ORDER BY id",
            (user.id,),
        ).fetchall()
    return [_row_to_order(row) for row in rows]


def orders_with_status(status: str) -> list[Order]:
    with connect() as db:
        rows = db.execute(
            "SELECT id, user_id, dish, quantity, total, status FROM orders WHERE status = ? ORDER BY id",
            (status,),
        ).fetchall()
    return [_row_to_order(row) for row in rows]


def set_status(order: Order, status: str) -> None:
    with connect() as db:
        db.execute("UPDATE orders SET status = ? WHERE id = ?", (status, order.id))
    order.status = status
    logger.info("Order %d status -> %s", order.id, status)


def all_orders() -> Iterator[Order]:
    """Give one order at a time, so a big table does not fill the memory."""
    with connect() as db:
        cursor = db.execute(
            "SELECT id, user_id, dish, quantity, total, status FROM orders ORDER BY id"
        )
        for row in cursor:
            yield _row_to_order(row)


def cancel_order(user: User, order_id: int) -> Order:
    """Cancel an unpaid ('placed') order owned by this user."""
    with connect() as db:
        row = db.execute(
            "SELECT id, user_id, dish, quantity, total, status FROM orders WHERE id = ? AND user_id = ?",
            (order_id, user.id),
        ).fetchone()
    if row is None:
        raise BadOrder(f"Order {order_id} was not found")
    order = _row_to_order(row)
    if order.status != "placed":
        raise BadOrder(
            f"Order {order_id} cannot be cancelled because it is already {order.status}"
        )
    set_status(order, "cancelled")
    return order
