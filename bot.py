"""
Главный файл Startup Scout Bot.

Telegram бот для мониторинга стартапов и получения ежедневных дайджестов.
"""

import asyncio
import logging
from datetime import datetime

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

from config import (
    TELEGRAM_BOT_TOKEN,
    LOG_LEVEL,
    LOG_FORMAT,
    LOG_FILE,
)
from database import init_db
from handlers.user import (
    start_command,
    help_command,
    digest_command,
    favorites_command,
    favorite_callback,
)
from scheduler import setup_scheduler

# Настройка логирования
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format=LOG_FORMAT,
    handlers=[
        logging.FileHandler(str(LOG_FILE).format(time=datetime.now())),
        logging.StreamHandler(),
    ],
)

logger = logging.getLogger(__name__)


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик ошибок."""
    logger.error("Произошла ошибка:", exc_info=context.error)
    
    if isinstance(update, Update) and update.effective_message:
        await update.effective_message.reply_text(
            "❌ Произошла ошибка при обработке запроса. "
            "Попробуй позже или обратись к администратору."
        )


async def post_init(application: Application) -> None:
    """Инициализация после запуска бота."""
    logger.info("Инициализация базы данных...")
    await init_db()
    logger.info("База данных инициализирована")
    
    logger.info("Настройка планировщика...")
    setup_scheduler(application)
    logger.info("Планировщик настроен")


def main() -> None:
    """Запуск бота."""
    logger.info("🚀 Запуск Startup Scout Bot...")
    
    # Создаем приложение
    application = (
        Application.builder()
        .token(TELEGRAM_BOT_TOKEN)
        .post_init(post_init)
        .build()
    )
    
    # Регистрируем handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("digest", digest_command))
    application.add_handler(CommandHandler("favorites", favorites_command))
    
    # Callback handlers
    application.add_handler(CallbackQueryHandler(favorite_callback, pattern="^fav_"))
    
    # Error handler
    application.add_error_handler(error_handler)
    
    # Запускаем бота
    logger.info("✅ Бот запущен и готов к работе!")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()

