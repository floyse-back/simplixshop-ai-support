from dotenv import load_dotenv
from os import getenv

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