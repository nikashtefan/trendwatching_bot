"""
Конфигурация для Startup Scout Bot.

Бот для мониторинга стартапов и получения ежедневных дайджестов.
"""

import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# Базовые пути
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = BASE_DIR / "logs"

# Создаем директории если их нет
DATA_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

# Telegram Bot
TELEGRAM_BOT_TOKEN: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
if not TELEGRAM_BOT_TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN не установлен в .env файле")

# ID пользователя (твой Telegram ID)
USER_ID: Optional[int] = int(os.getenv("USER_ID", "0")) if os.getenv("USER_ID") else None

# База данных
DATABASE_URL: str = os.getenv(
    "DATABASE_URL",
    f"sqlite+aiosqlite:///{BASE_DIR}/startup_scout.db"
)

# AI API настройки (используем бесплатные альтернативы)
# Groq - бесплатный API с Llama модели
GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")

# Serper API для поиска (бесплатно 2500 запросов/месяц)
SERPER_API_KEY: str = os.getenv("SERPER_API_KEY", "")

# Или Google Custom Search (бесплатно 100 запросов/день)
GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", "")
GOOGLE_CSE_ID: str = os.getenv("GOOGLE_CSE_ID", "")

# Настройки парсинга стартапов
STARTUP_SOURCES = [
    "techcrunch.com/tag/startups",
    "ycombinator.com/companies",
    "crunchbase.com",
    "producthunt.com",
    "betalist.com",
]

# Минимальная стадия инвестиций (seed и выше)
MIN_FUNDING_STAGE = "seed"

# Количество стартапов в дневном дайджесте
DAILY_DIGEST_COUNT = 5

# Время отправки дайджеста (по МСК)
DIGEST_SEND_TIME = "09:00"

# Настройки логирования
LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_FILE = LOGS_DIR / "bot_{time:YYYY-MM-DD}.log"

# Ключевые слова для фильтрации стартапов
KEYWORDS = [
    "seed funding",
    "series A",
    "series B",
    "YC",
    "Y Combinator",
    "investment",
    "raised",
    "startup",
    "AI startup",
    "ML startup",
    "SaaS",
]

# Регионы для фильтрации
REGIONS = ["USA", "Europe", "Global", "Russia"]

# Технологические категории
TECH_CATEGORIES = [
    "AI/ML",
    "SaaS",
    "FinTech",
    "HealthTech",
    "EdTech",
    "E-commerce",
    "Marketplace",
    "Developer Tools",
    "Productivity",
    "Other",
]




