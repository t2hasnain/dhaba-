"""GET /menu and GET /menu/{dish_id}. (Milestone 3)

Docs: https://fastapi.tiangolo.com/tutorial/query-param-models/
      https://fastapi.tiangolo.com/tutorial/path-params-numeric-validations/
      https://fastapi.tiangolo.com/tutorial/response-model/
"""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Query
from sqlmodel import col, select

from app.database import SessionDep
from app.models import Dish
from app.schemas import DishPublic, MenuFilter

router = APIRouter(prefix="/menu", tags=["menu"])


# TODO Milestone 3: GET /menu  (the path is "" because the router already has prefix="/menu")
#   def read_menu(filters: Annotated[MenuFilter, Query()], session: SessionDep) -> list[DishPublic]:
#   1. Start with select(Dish).where(Dish.available == True)
#   2. Add a .where() for each filter that is not None:
#        max_price -> Dish.price <= max_price
#        spicy     -> Dish.spicy == spicy
#        search    -> col(Dish.name).icontains(search)
#   3. Order by name, run it with session.exec(...).all() and return the list.
#      The return type -> list[DishPublic] removes "available" from the answer.


# TODO Milestone 3: GET /menu/{dish_id}
#   dish_id: Annotated[int, Path(ge=1)]
#   No dish, or not available? raise HTTPException(status_code=404, detail="Dish not found")
#   Return type: DishPublic
