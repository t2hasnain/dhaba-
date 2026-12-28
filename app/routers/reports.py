"""GET /reports/sales for staff. (Milestone 7)"""

from collections import Counter

from fastapi import APIRouter
from sqlmodel import select

from app.database import SessionDep
from app.models import Order
from app.schemas import SalesReport
from app.security import StaffUser

router = APIRouter(prefix="/reports", tags=["reports"])


# TODO Milestone 7: GET /reports/sales   staff only (staff: StaffUser), returns SalesReport
#   orders:      how many orders exist
#   by_status:   {"delivered": 3, "failed": 1, ...}  sorted by status name. Counter helps
#   revenue:     the sum of total, ONLY for delivered orders
#   best_seller: the dish with the highest quantity in delivered orders, or None
