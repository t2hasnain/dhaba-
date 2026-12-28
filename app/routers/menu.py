"""GET /menu, GET /menu/{dish_id}, and staff menu management (bonus).

Docs: https://fastapi.tiangolo.com/tutorial/query-param-models/
      https://fastapi.tiangolo.com/tutorial/path-params-numeric-validations/
      https://fastapi.tiangolo.com/tutorial/response-model/
"""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Query, status
from sqlalchemy.exc import IntegrityError
from sqlmodel import col, select

from app.database import SessionDep
from app.models import Dish
from app.schemas import DishAdminPublic, DishCreate, DishPublic, DishUpdate, MenuFilter
from app.security import StaffUser

router = APIRouter(prefix="/menu", tags=["menu"])


@router.get("")
def read_menu(filters: Annotated[MenuFilter, Query()], session: SessionDep) -> list[DishPublic]:
    query = select(Dish).where(Dish.available == True)  # noqa: E712
    if filters.max_price is not None:
        query = query.where(Dish.price <= filters.max_price)
    if filters.spicy is not None:
        query = query.where(Dish.spicy == filters.spicy)
    if filters.search is not None:
        query = query.where(col(Dish.name).icontains(filters.search))
    return session.exec(query.order_by(Dish.name)).all()


@router.get("/all")
def read_all_dishes(staff: StaffUser, session: SessionDep) -> list[DishAdminPublic]:
    """Staff only: list every dish including sold-out items."""
    return session.exec(select(Dish).order_by(Dish.name)).all()


@router.get("/{dish_id}")
def read_dish(dish_id: Annotated[int, Path(ge=1)], session: SessionDep) -> DishPublic:
    dish = session.get(Dish, dish_id)
    if dish is None or not dish.available:
        raise HTTPException(status_code=404, detail="Dish not found")
    return dish


@router.post("", status_code=status.HTTP_201_CREATED)
def create_dish(body: DishCreate, staff: StaffUser, session: SessionDep) -> DishAdminPublic:
    """Bonus (staff only): add a new dish to the menu."""
    dish = Dish(
        name=body.name,
        price=body.price,
        spicy=body.spicy,
        available=body.available,
    )
    session.add(dish)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=409, detail="Dish name already exists")
    session.refresh(dish)
    return dish


@router.patch("/{dish_id}")
def update_dish(
    dish_id: Annotated[int, Path(ge=1)],
    body: DishUpdate,
    staff: StaffUser,
    session: SessionDep,
) -> DishAdminPublic:
    """Bonus (staff only): update price, name, spicy flag, or availability."""
    dish = session.get(Dish, dish_id)
    if dish is None:
        raise HTTPException(status_code=404, detail="Dish not found")
    updates = body.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(dish, field, value)
    session.add(dish)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=409, detail="Dish name already exists")
    session.refresh(dish)
    return dish
