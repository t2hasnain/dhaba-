"""All settings in one place. Values come from .env."""
import os

from dotenv import load_dotenv

load_dotenv()

_IS_VERCEL = bool(os.getenv("VERCEL"))
DB_PATH: str = os.getenv("DB_PATH", "/tmp/dhaba.db" if _IS_VERCEL else "dhaba.db")
LOG_FILE: str = os.getenv("LOG_FILE", "/tmp/dhaba.log" if _IS_VERCEL else "dhaba.log")
REPORT_FILE: str = os.getenv(
    "REPORT_FILE", "/tmp/report.json" if _IS_VERCEL else "report.json"
)
WEATHER_URL: str = os.getenv(
    "WEATHER_URL", "https://api.open-meteo.com/v1/forecast"
)
STOVES: int = int(os.getenv("STOVES", "2"))
PAYMENT_TIMEOUT: float = float(os.getenv("PAYMENT_TIMEOUT", "2"))
