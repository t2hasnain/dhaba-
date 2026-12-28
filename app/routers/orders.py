"""Place, list, read, cancel and watch orders. (Milestones 5 and 7)

Docs: https://fastapi.tiangolo.com/tutorial/body/
      https://fastapi.tiangolo.com/tutorial/dependencies/sub-dependencies/
      https://fastapi.tiangolo.com/tutorial/server-sent-events/
"""

import asyncio
import time
from collections.abc import AsyncIterable
from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query
from fastapi.sse import EventSourceResponse, ServerSentEvent
from sqlalchemy import update
from sqlmodel import Session, col, select

from app.config import get_settings
from app.database import SessionDep, engine
from app.errors import BadOrder, CannotCancel, OrderNotFound
from app.models import Dish, Order, OrderItem
from app.schemas import FINAL_STATUSES, OrderCreate, OrderPublic, OrderStatus, StatusEvent
from app.security import CurrentUser

router = APIRouter(prefix="/orders", tags=["orders"])


def get_owned_order(order_id: Annotated[int, Path(ge=1)], user: CurrentUser, session: SessionDep) -> Order:
    """A dependency: the order, if it is yours (staff may see all). Otherwise 404, never 403:
    a stranger must not even learn that the order exists."""
    # TODO Milestone 5: session.get(Order, order_id). None, or not yours and you are not staff?
    #   raise OrderNotFound(). Otherwise return the order.
    raise NotImplementedError("Milestone 5")


OwnedOrder = Annotated[Order, Depends(get_owned_order)]


# TODO Milestone 5: POST /orders   status_code 201, body OrderCreate, returns OrderPublic
#   1. Load all the dishes of the order in ONE query: select(Dish).where(col(Dish.id).in_(ids))
#   2. Make Order(user_id=user.id, address=..., note=...)
#   3. For each item: unknown dish? raise BadOrder(f"We do not sell dish {dish_id}")
#                     not available? raise BadOrder(f"{dish.name} is sold out today")
#      else order.items.append(OrderItem(...)). The PRICE comes from the dish in OUR database.
#   4. order.total = the sum of line_total. add, commit, refresh
#   5. return OrderPublic.model_validate(order)


# TODO Milestone 5: GET /orders   returns list[OrderPublic], your orders only, newest first
#   Query parameters: status: OrderStatus | None = None
#                     limit: Annotated[int, Query(ge=1, le=50)] = 20
#                     offset: Annotated[int, Query(ge=0)] = 0


# TODO Milestone 5: GET /orders/{order_id}   one parameter: order: OwnedOrder. Returns OrderPublic


# TODO Milestone 5: POST /orders/{order_id}/cancel   returns OrderPublic
#   Change the status ONLY IF it is still "placed", in one command (the kitchen may take it now):
#     result = session.execute(update(Order).where(Order.id == order.id, Order.status == "placed")
#                                           .values(status="cancelled"))
#   commit. result.rowcount is not 1? raise CannotCancel(). Else refresh(order) and return it.


def current_status(order_id: int) -> StatusEvent:
    """READY. A NEW session each time, so we always read the latest status."""
    with Session(engine) as session:
        order = session.get(Order, order_id)
        return StatusEvent(order_id=order.id, status=order.status, delivery_minutes=order.delivery_minutes)


# TODO Milestone 7: GET /orders/{order_id}/events   live status with Server-Sent Events
#   @router.get("/{order_id}/events", response_class=EventSourceResponse)
#   async def order_events(order: OwnedOrder) -> AsyncIterable[ServerSentEvent]:
#   Loop until time.monotonic() passes events_max_seconds:
#     1. event = current_status(order.id)
#     2. Different from the last one? yield ServerSentEvent(data=event, event="status")
#     3. event.status in FINAL_STATUSES? return   (the stream ends)
#     4. await asyncio.sleep(<the poll_seconds setting>)
