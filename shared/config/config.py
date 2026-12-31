from dotenv import load_dotenv
from os import getenv

from shared.app_errors import ConfigurationError

load_dotenv()


BOT_TOKEN = getenv("TELEGRAM_TOKEN_KEY")

DB_RUNNER_SYNC = getenv("DB_RUNNER_SYNC")

DB_USER = getenv("DB_USER")
DB_PASSWORD = getenv("DB_PASSWORD")
DB_RUNNER = getenv("DB_RUNNER")
DB_HOST = getenv("DB_HOST")
DB_NAME = getenv("DB_NAME")
DB_PORT = getenv("DB_PORT")

DB_URL_CONNECT = F"{DB_RUNNER}://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

DB_URL_CONNECT_SYNC = F"{DB_RUNNER_SYNC}://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

GEMINI_API_KEY = getenv("GEMINI_API_KEY")

REDIS_URL = getenv("REDIS_URL", "redis://localhost:6380/0")


def get_manager_telegram_id() -> int | None:
    manager_id = getenv("MANAGER_TELEGRAM_ID")
    if manager_id is None or not manager_id.strip():
        return None
    try:
        parsed_id = int(manager_id)
    except ValueError as error:
        raise ConfigurationError("MANAGER_TELEGRAM_ID must be an integer") from error
    if parsed_id <= 0:
        raise ConfigurationError("MANAGER_TELEGRAM_ID must be a positive integer")
    return parsed_id