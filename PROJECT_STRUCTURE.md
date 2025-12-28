# 📁 Структура проекта Startup Scout Bot

## 🏗️ Обзор архитектуры

```
startup_scout_bot/
├── 📄 bot.py                    # Точка входа, инициализация бота
├── ⚙️ config.py                 # Конфигурация и переменные окружения
├── 📅 scheduler.py              # Планировщик автоматической отправки
│
├── 📊 database/                 # Работа с базой данных
│   ├── __init__.py             # Инициализация БД и сессий
│   ├── models.py               # SQLAlchemy модели (User, Startup, Favorite)
│   └── crud.py                 # CRUD операции
│
├── 🎮 handlers/                 # Telegram handlers
│   ├── __init__.py
│   └── user.py                 # Пользовательские команды
│
├── 🤖 services/                 # Бизнес-логика и внешние API
│   ├── __init__.py
│   └── ai_parser.py            # AI-парсинг стартапов
│
├── 📚 Документация
│   ├── START_HERE.md           # 👈 НАЧНИ ОТСЮДА
│   ├── QUICK_START.md          # Быстрый старт за 5 минут
│   ├── README.md               # Полная документация
│   ├── API_KEYS_GUIDE.md       # Как получить API ключи
│   ├── EXAMPLES.md             # Примеры использования
│   ├── FREE_ALTERNATIVES.md    # Бесплатные альтернативы API
│   └── PROJECT_STRUCTURE.md    # Этот файл
│
├── 🔧 Конфигурация
│   ├── requirements.txt        # Python зависимости
│   ├── env_example.txt         # Пример .env файла
│   ├── .gitignore             # Игнорируемые файлы
│   └── __init__.py            # Инициализация пакета
│
└── 📂 data/ (создается автоматически)
    ├── startup_scout.db        # SQLite база данных
    └── logs/                   # Логи работы бота
```

---

## 📄 Описание файлов

### Основные файлы

#### `bot.py` - Точка входа
```python
# Что делает:
- Инициализирует Telegram бота
- Регистрирует handlers
- Настраивает планировщик
- Обрабатывает ошибки

# Как запустить:
python bot.py
```

#### `config.py` - Конфигурация
```python
# Содержит:
- Переменные окружения (токены, ключи)
- Настройки бота (время отправки, количество стартапов)
- Пути к файлам и директориям
- Константы (категории, источники)

# Что можно настроить:
DIGEST_SEND_TIME = "09:00"  # Время отправки
DAILY_DIGEST_COUNT = 5       # Количество стартапов
```

#### `scheduler.py` - Планировщик
```python
# Что делает:
- Настраивает автоматическую отправку дайджестов
- Запускает задачи по расписанию (cron)
- Парсит новые стартапы если нужно
- Отправляет карточки пользователю

# Расписание:
- Ежедневно в DIGEST_SEND_TIME (по умолчанию 09:00 МСК)
```

---

### 📊 Database (База данных)

#### `database/__init__.py`
```python
# Что делает:
- Создает async engine для SQLAlchemy
- Настраивает фабрику сессий
- Инициализирует таблицы БД

# Функции:
- init_db() - создает таблицы
- get_session() - возвращает сессию
```

#### `database/models.py`
```python
# Модели:
1. User - пользователи бота
   - telegram_id, username, first_name, last_name
   - digest_time, digest_count (настройки)

2. Startup - стартапы
   - name, description, country, city
   - funding_stage, funding_amount
   - tech_category, tech_maturity
   - russia_potential, source_url

3. Favorite - избранное
   - user_id, startup_id
   - notes (личные заметки)

4. DigestLog - история дайджестов
   - user_id, sent_at, startup_ids
```

#### `database/crud.py`
```python
# CRUD операции:

# Users
- get_or_create_user()
- get_user_by_telegram_id()

# Startups
- create_startup()
- get_startup_by_id()
- get_unsent_startups()
- mark_startups_as_sent()
- search_startups()

# Favorites
- add_to_favorites()
- remove_from_favorites()
- get_user_favorites()
- is_favorite()

# Logs
- create_digest_log()
- get_user_digest_history()
```

---

### 🎮 Handlers (Обработчики команд)

#### `handlers/user.py`
```python
# Команды:
- start_command() - /start
- help_command() - /help
- digest_command() - /digest
- favorites_command() - /favorites

# Callbacks:
- favorite_callback() - нажатие на ❤️

# Утилиты:
- send_startup_card() - отправка карточки стартапа
```

---

### 🤖 Services (Сервисы)

#### `services/ai_parser.py`
```python
# Класс AIStartupParser:

# Поиск:
- search_startups() - главный метод поиска
- _search_with_serper() - через Serper API
- _search_with_google() - через Google CSE

# AI анализ:
- analyze_startup_with_ai() - анализ одного стартапа
- _build_analysis_prompt() - создание промпта
- _call_groq_api() - вызов Groq API
- _parse_ai_response() - парсинг JSON ответа

# Основной метод:
- fetch_daily_startups() - получает N стартапов
  1. Ищет через поисковый API
  2. Анализирует каждый через AI
  3. Фильтрует валидные
  4. Возвращает список Dict
```

---

## 🔄 Поток данных

### 1. Автоматическая отправка дайджеста

```
Планировщик (09:00 МСК)
    ↓
scheduler.send_daily_digest()
    ↓
Проверка БД: есть неотправленные стартапы?
    ↓ Нет
ai_parser.fetch_daily_startups()
    ↓
    ├─→ search_startups() - поиск через Serper/Google
    ↓
    ├─→ analyze_startup_with_ai() - AI анализ каждого
    ↓
    └─→ Сохранение в БД (crud.create_startup)
    ↓
Отправка карточек пользователю
    ↓
Логирование (create_digest_log)
    ↓
Пометка как отправленные (mark_startups_as_sent)
```

### 2. Ручной запрос дайджеста (/digest)

```
Пользователь → /digest
    ↓
handlers/user.digest_command()
    ↓
Аналогично автоматической отправке
    ↓
Отправка карточек в чат
```

### 3. Добавление в избранное

```
Пользователь → нажимает ❤️
    ↓
handlers/user.favorite_callback()
    ↓
Проверка: уже в избранном?
    ↓ Нет
crud.add_to_favorites()
    ↓
Обновление кнопки (❤️ → 💔)
```

### 4. Просмотр избранного

```
Пользователь → /favorites
    ↓
handlers/user.favorites_command()
    ↓
crud.get_user_favorites()
    ↓
Отправка карточек избранных стартапов
```

---

## 🗄️ Схема базы данных

```sql
┌─────────────────┐
│     users       │
├─────────────────┤
│ id (PK)         │
│ telegram_id     │◄─────┐
│ username        │      │
│ first_name      │      │
│ last_name       │      │
│ created_at      │      │
│ digest_time     │      │
│ digest_count    │      │
└─────────────────┘      │
                         │
                         │
┌─────────────────┐      │      ┌─────────────────┐
│   startups      │      │      │   favorites     │
├─────────────────┤      │      ├─────────────────┤
│ id (PK)         │◄─────┼──────┤ startup_id (FK) │
│ name            │      │      │ user_id (FK)    │──┐
│ description     │      │      │ created_at      │  │
│ country         │      │      │ notes           │  │
│ city            │      │      └─────────────────┘  │
│ update_type     │      │                           │
│ funding_stage   │      │                           │
│ funding_amount  │      │      ┌─────────────────┐  │
│ tech_category   │      │      │  digest_logs    │  │
│ tech_maturity   │      │      ├─────────────────┤  │
│ russia_potential│      │      │ id (PK)         │  │
│ source_url      │      │      │ user_id (FK)    │──┘
│ is_sent         │      │      │ sent_at         │
│ sent_at         │      │      │ startups_count  │
└─────────────────┘      │      │ startup_ids     │
                         │      └─────────────────┘
                         │
                         └──────────────────────────────┘
```

---

## 🔌 Внешние зависимости

### Python библиотеки (requirements.txt)

```python
# Telegram
python-telegram-bot==21.7  # Работа с Telegram Bot API

# Database
SQLAlchemy==2.0.35         # ORM для работы с БД
aiosqlite==0.20.0          # Async драйвер для SQLite

# Scheduling
APScheduler==3.10.4        # Планировщик задач

# HTTP
httpx==0.28.1              # Async HTTP клиент

# Utils
python-dotenv==1.0.1       # Загрузка .env файлов
loguru==0.7.2              # Улучшенное логирование
```

### Внешние API

```
1. Telegram Bot API
   - Отправка сообщений
   - Обработка команд
   - Inline кнопки

2. Groq API (AI анализ)
   - Модель: Llama 3.3 70B
   - Лимит: 14,400 запросов/день
   - Бесплатно

3. Serper API (поиск)
   - Google Search API
   - Лимит: 2,500 запросов/месяц
   - Бесплатно

4. Google Custom Search (альтернатива)
   - Лимит: 100 запросов/день
   - Бесплатно
```

---

## 🎨 Дизайн паттерны

### 1. Repository Pattern
```python
# Вся работа с БД через CRUD функции
# Handlers не работают с БД напрямую
handlers/user.py → database/crud.py → database/models.py
```

### 2. Service Layer
```python
# Бизнес-логика в services
# Handlers только вызывают services
handlers/user.py → services/ai_parser.py → External APIs
```

### 3. Dependency Injection
```python
# Сессии БД создаются через контекстный менеджер
async with AsyncSessionLocal() as session:
    user = await get_or_create_user(session, ...)
```

### 4. Singleton
```python
# Один экземпляр парсера на все приложение
startup_parser = AIStartupParser()
```

---

## 🔧 Точки расширения

### Добавить новый источник данных

1. Создай новый метод в `services/ai_parser.py`:
```python
async def _search_with_newsapi(self, query: str) -> List[Dict]:
    # Твоя реализация
    pass
```

2. Добавь в `search_startups()`:
```python
if self.newsapi_key:
    return await self._search_with_newsapi(query)
```

### Добавить новую команду

1. Создай handler в `handlers/user.py`:
```python
async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Показать статистику
    pass
```

2. Зарегистрируй в `bot.py`:
```python
application.add_handler(CommandHandler("stats", stats_command))
```

### Добавить новую модель БД

1. Создай модель в `database/models.py`:
```python
class Comment(Base):
    __tablename__ = "comments"
    # поля
```

2. Добавь CRUD в `database/crud.py`:
```python
async def create_comment(...):
    pass
```

3. Запусти миграцию:
```python
await init_db()  # Создаст новую таблицу
```

---

## 📊 Метрики и мониторинг

### Логирование

```python
# Логи сохраняются в:
logs/bot_YYYY-MM-DD.log

# Уровни логирования:
DEBUG - детальная информация для отладки
INFO - обычная работа бота
WARNING - предупреждения
ERROR - ошибки с traceback
```

### База данных

```python
# Проверить количество стартапов:
SELECT COUNT(*) FROM startups;

# Проверить избранное пользователя:
SELECT COUNT(*) FROM favorites WHERE user_id = ?;

# История дайджестов:
SELECT * FROM digest_logs ORDER BY sent_at DESC;
```

---

## 🚀 Развертывание

### Локально (для разработки)

```bash
python bot.py
```

### На сервере (production)

```bash
# Используй systemd service или supervisor
# Или запусти в screen/tmux

screen -S startup_bot
cd startup_scout_bot
source venv/bin/activate
python bot.py
# Ctrl+A, D для detach
```

### Docker (опционально)

```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "bot.py"]
```

---

## 📚 Дополнительные ресурсы

- [START_HERE.md](START_HERE.md) - Начни отсюда
- [QUICK_START.md](QUICK_START.md) - Быстрый старт
- [API_KEYS_GUIDE.md](API_KEYS_GUIDE.md) - Получение API ключей
- [EXAMPLES.md](EXAMPLES.md) - Примеры использования
- [FREE_ALTERNATIVES.md](FREE_ALTERNATIVES.md) - Бесплатные альтернативы

---

## 🤝 Контрибьюция

Хочешь улучшить бота? Вот как:

1. Fork репозитория
2. Создай feature branch
3. Сделай изменения
4. Добавь тесты (если нужно)
5. Создай Pull Request

---

**Теперь ты знаешь всё о структуре проекта! 🎉**




