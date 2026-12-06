
import os
from pathlib import Path
from datetime import timezone, timedelta

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


def get_int_setting(name, default, minimum, maximum):
    try:
        value = int(os.getenv(name, str(default)))
    except (ValueError, TypeError):
        return default

    return max(minimum, min(value, maximum))


GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)

AI_MAX_RETRIES = get_int_setting(
    "AI_MAX_RETRIES", 3, 1, 5
)

AI_RETRY_DELAY = get_int_setting(
    "AI_RETRY_DELAY", 5, 1, 30
)

AI_MAX_INPUT_LENGTH = get_int_setting(
    "AI_MAX_INPUT_LENGTH", 5000, 100, 20000
)

AI_MAX_TASKS = get_int_setting(
    "AI_MAX_TASKS", 10, 1, 20
)

APP_TIMEZONE = "Asia/Kolkata"

IST = timezone(
    timedelta(hours=5, minutes=30)
)

DEMO_MODE = True

ENABLE_EXTERNAL_EXECUTION = False
