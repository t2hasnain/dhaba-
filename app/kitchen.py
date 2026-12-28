"""The kitchen: many orders at once, but only STOVES dishes on the fire. (Milestone 6)

Three helpers are READY. You write process_order() and process_all().
Docs: https://docs.python.org/3/library/asyncio-task.html#task-groups
      https://docs.python.org/3/library/asyncio-sync.html#semaphore
"""

import asyncio
import logging

import httpx2
from sqlalchemy import update
from sqlmodel import Session

from app.config import get_settings
from app.database import engine
from app.errors import PaymentFailed
from app.models import Order
from app.services import delivery_minutes, take_payment

log = logging.getLogger(__name__)


def claim_waiting_orders() -> list[tuple[int, int]]:
    """READY. Move every "placed" order to "paying" in ONE database command.

    Returns [(order_id, total), ...]. Because the database does the check and the
    change together, pressing "cook" twice never pays an order twice.
    """
    with Session(engine) as session:
        rows = session.execute(
            update(Order)
            .where(Order.status == "placed")
            .values(status="paying")
            .returning(Order.id, Order.total)
        ).all()
        session.commit()
    return sorted((row.id, row.total) for row in rows)


def set_status(order_id: int, status: str, minutes: int | None = None) -> None:
    """READY. Save the new status of one order (and the delivery time, if given)."""
    with Session(engine) as session:
        order = session.get(Order, order_id)
        order.status = status
        if minutes is not None:
            order.delivery_minutes = minutes
        session.add(order)
        session.commit()
    log.info("Order %d: %s", order_id, status)


async def cook_dish(order_id: int) -> None:
    """READY. Cooking takes COOK_SECONDS. Call it only while you hold a stove."""
    await asyncio.sleep(get_settings().cook_seconds)


async def process_order(order_id: int, total: int, stoves: asyncio.Semaphore, minutes: int) -> None:
    """paying -> paid -> cooking -> delivered.  Payment failed: failed, and stop (this order only)."""
    # TODO Milestone 6:
    # 1. await take_payment(order_id, total). PaymentFailed? set_status(order_id, "failed") and return.
    #    Catch it HERE: an error that leaves this function cancels every other order in the TaskGroup.
    # 2. set_status(order_id, "paid")
    # 3. async with stoves:  set "cooking", then await cook_dish(order_id)
    # 4. set_status(order_id, "delivered", minutes=minutes)
    raise NotImplementedError("Milestone 6")


async def process_all(claimed: list[tuple[int, int]], client: httpx2.AsyncClient) -> None:
    """Runs as a background task: all claimed orders together, in one TaskGroup."""
    # TODO Milestone 6:
    # 1. minutes = await delivery_minutes(client)      (once, for all orders)
    # 2. stoves = asyncio.Semaphore(<the stoves setting>)
    # 3. async with asyncio.TaskGroup() as tg: one tg.create_task(process_order(...)) per order
    # 4. log one INFO line when all are finished
    raise NotImplementedError("Milestone 6")
