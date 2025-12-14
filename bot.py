# bot.py
import os
import logging
from dotenv import load_dotenv
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters
from handlers import wake_up, say_hi, handle_location

load_dotenv()

logger = logging.getLogger(__name__)

def run_bot():
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    if not token:
        logger.error("Ошибка: TOKEN не найден в переменных окружения")
        return
    
    app = ApplicationBuilder().token(token).build()

    app.add_handler(CommandHandler('start', wake_up))
    app.add_handler(MessageHandler(filters.TEXT, say_hi))
    app.add_handler(MessageHandler(filters.LOCATION, handle_location))

    logger.info("Bot is starting...")
    app.run_polling(poll_interval=20.0)