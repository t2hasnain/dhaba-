"""Settings from .env with pydantic-settings. (Milestone 1)

Docs: https://fastapi.tiangolo.com/advanced/settings/
"""

from functools import lru_cache
from typing import Annotated

from fastapi import Depends
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Two examples. pydantic-settings reads APP_NAME and DATABASE_URL from .env
    app_name: str = "Dhaba Express Online"
    database_url: str = "sqlite:///./db/dhaba.db"

    # TODO Milestone 1: add the other settings. Look at .env.example for their names.
    # Use Field() for the rules (the tests check them):
    #   secret_key         text, NO default, at least 32 characters
    #   algorithm          text, default "HS256"
    #   token_minutes      whole number, default 30, from 1 to 1440
    #   staff_username     text, default "owner"
    #   staff_password     text, NO default, at least 8 characters
    #   stoves             whole number, default 2, from 1 to 10
    #   cook_seconds       decimal number, default 2, 0 or more
    #   payment_timeout    decimal number, default 2, more than 0
    #   payment_fail_rate  decimal number, default 0.2, from 0 to 1
    #   payment_max_delay  decimal number, default 3, 0 or more
    #   weather_url        text, default "https://api.open-meteo.com/v1/forecast"
    #   city_lat           decimal number, default 24.86
    #   city_lon           decimal number, default 67.01
    #   poll_seconds       decimal number, default 0.5, more than 0
    #   events_max_seconds decimal number, default 300, more than 0


@lru_cache
def get_settings() -> Settings:
    """Read .env once. Every later call returns the same object."""
    return Settings()


SettingsDep = Annotated[Settings, Depends(get_settings)]
