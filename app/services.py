"""Other companies' services: the weather API and the payment company. (Milestone 6)

Docs: https://fastapi.tiangolo.com/advanced/lifespan/
      https://docs.python.org/3/library/asyncio-task.html#timeouts
      https://open-meteo.com/en/docs
"""

import asyncio
import logging
from typing import Annotated

import httpx2
from fastapi import Depends

from app import payment_company
from app.config import get_settings
from app.errors import PaymentFailed
from app.retry import retry

log = logging.getLogger(__name__)


async def weather_client():
    """Lifespan dependency: ONE http client for the whole app, closed when the app stops."""
    # TODO Milestone 6: open httpx2.AsyncClient(timeout=5) with "async with", and yield it.
    #      (Delete the raise line. The tests give a fake client instead of this one.)
    raise NotImplementedError("Milestone 6: write weather_client()")


WeatherClient = Annotated[httpx2.AsyncClient, Depends(weather_client, scope="lifespan")]


async def delivery_minutes(client: httpx2.AsyncClient) -> int:
    """50 minutes when it rains in the city, otherwise 30. Any problem: 30."""
    # TODO Milestone 6:
    # 1. params: latitude=city_lat, longitude=city_lon, current="rain"
    # 2. response = await client.get(settings.weather_url, params=params), then raise_for_status()
    # 3. rain = float(response.json()["current"]["rain"])
    # 4. Catch httpx2.HTTPError, KeyError, TypeError and ValueError: log a WARNING, return 30
    # 5. return 50 if rain > 0 else 30
    raise NotImplementedError("Milestone 6")


# TODO Milestone 6: put @retry(times=3, on=PaymentFailed) on this function
async def take_payment(order_id: int, amount: int) -> str:
    """Charge within PAYMENT_TIMEOUT seconds. Slow or broken: PaymentFailed."""
    # TODO Milestone 6:
    # 1. async with asyncio.timeout(settings.payment_timeout):
    #        return await payment_company.charge(order_id, amount)
    #    (call it like this, through the module, so the tests can replace it)
    # 2. TimeoutError or ConnectionError? raise PaymentFailed(...) from error
    raise NotImplementedError("Milestone 6")
