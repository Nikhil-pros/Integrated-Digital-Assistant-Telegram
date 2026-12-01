
import os
from dotenv import load_dotenv

# Load the project's .env file
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(BASE_DIR, ".env"))

# Telegram configuration
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN") or os.getenv("BOT_TOKEN", "")

# Keep compatibility with other project files
TELEGRAM_BOT_TOKEN = BOT_TOKEN

# Other configuration
NEWS_LANGUAGE = os.getenv("NEWS_LANGUAGE", "en")
REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "12"))
OMDB_API_KEY = os.getenv("OMDB_API_KEY", "")


def validate_config():
    if not BOT_TOKEN:
        raise ValueError(
            "Telegram bot token is missing. Check TELEGRAM_BOT_TOKEN in your .env file."
        )
