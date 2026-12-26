"""Turn all orders into one summary."""
import json
from collections import Counter
from collections.abc import Iterable

from dhaba.models import Order


def build_report(orders: Iterable[Order]) -> dict:
    total_orders = 0
    by_status: Counter[str] = Counter()
    revenue = 0
    sold_dishes: Counter[str] = Counter()

    for order in orders:
        total_orders += 1
        by_status[order.status] += 1
        if order.status == "delivered":
            revenue += order.total
            sold_dishes[order.dish] += order.quantity

    best_seller = sold_dishes.most_common(1)[0][0] if sold_dishes else None
    return {
        "orders": total_orders,
        "by_status": dict(by_status),
        "revenue": revenue,
        "best_seller": best_seller,
    }


def save_report(report: dict, path: str = "report.json") -> None:
    with open(path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=2)
