"""POST /kitchen/cook: staff start the kitchen. (Milestone 6)

Docs: https://fastapi.tiangolo.com/tutorial/background-tasks/
"""

from fastapi import APIRouter, BackgroundTasks, status

from app.kitchen import claim_waiting_orders, process_all
from app.schemas import CookStarted
from app.security import StaffUser
from app.services import WeatherClient

router = APIRouter(prefix="/kitchen", tags=["kitchen"])


# TODO Milestone 6: POST /kitchen/cook   status_code 202 (Accepted), returns CookStarted
#   Parameters: staff: StaffUser, client: WeatherClient, background_tasks: BackgroundTasks
#   1. claimed = claim_waiting_orders()
#   2. Something claimed? background_tasks.add_task(process_all, claimed, client)
#   3. return CookStarted(waiting=len(claimed))   (the answer goes out BEFORE the cooking)
