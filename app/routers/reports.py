"""GET /reports/sales for staff. (Milestone 7)"""

from collections import Counter

from fastapi import APIRouter
from sqlmodel import select

from app.database import SessionDep
from app.models import Order
from app.schemas import SalesReport
from app.security import StaffUser

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/sales")
def sales_report(staff: StaffUser, session: SessionDep) -> SalesReport:
    orders = session.exec(select(Order)).all()
    status_counts = Counter(order.status for order in orders)
    by_status = dict(sorted(status_counts.items()))
    delivered = [order for order in orders if order.status == "delivered"]
    revenue = sum(order.total for order in delivered)
    dish_counts: Counter[str] = Counter()
    for order in delivered:
        for item in order.items:
            dish_counts[item.dish_name] += item.quantity
    best_seller = dish_counts.most_common(1)[0][0] if dish_counts else None
    return SalesReport(
        orders=len(orders),
        by_status=by_status,
        revenue=revenue,
        best_seller=best_seller,
    )
