"""All settings in one place. Values come from .env."""
import os

from dotenv import load_dotenv

load_dotenv()

_IS_SERVERLESS = bool(os.getenv("VERCEL") or os.getenv("AWS_LAMBDA_FUNCTION_NAME"))


def _writable_path(env_name: str, default_name: str) -> str:
    value = os.getenv(env_name, default_name)
    if _IS_SERVERLESS and not os.path.isabs(value):
        return os.path.join("/tmp", os.path.basename(value))
    return value


DB_PATH: str = _writable_path("DB_PATH", "dhaba.db")
LOG_FILE: str = _writable_path("LOG_FILE", "dhaba.log")
REPORT_FILE: str = _writable_path("REPORT_FILE", "report.json")
WEATHER_URL: str = os.getenv(
    "WEATHER_URL", "https://api.open-meteo.com/v1/forecast"
)
STOVES: int = int(os.getenv("STOVES", "2"))
PAYMENT_TIMEOUT: float = float(os.getenv("PAYMENT_TIMEOUT", "2"))
