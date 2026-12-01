import logging
from telegram.ext import Application
from .config import BOT_TOKEN, validate_config
from .handlers import register_handlers

logging.basicConfig(format="%(asctime)s | %(levelname)s | %(name)s | %(message)s", level=logging.INFO)

def main():
    validate_config()
    app = Application.builder().token(BOT_TOKEN).build()
    register_handlers(app)
    logging.getLogger(__name__).info("Integrated Digital Assistant is starting...")
    app.run_polling(allowed_updates=["message", "callback_query"])

if __name__ == "__main__":
    main()
