# 💰 Бесплатные альтернативы API

## Проблема: Хочу использовать бота бесплатно

Все предложенные API имеют бесплатные тарифы, но есть лимиты. Вот альтернативы если лимиты закончились или хочешь совсем бесплатно.

---

## 🤖 Альтернативы для AI анализа (вместо Groq)

### 1. OpenRouter (РЕКОМЕНДУЕТСЯ)

**Бесплатные лимиты:**
- Несколько моделей полностью бесплатны
- Включая Llama 3.1 70B

**Как подключить:**

1. Зарегистрируйся на https://openrouter.ai/
2. Получи API ключ
3. В `config.py` добавь:

```python
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
```

4. В `services/ai_parser.py` измени метод `_call_groq_api`:

```python
async def _call_openrouter_api(self, prompt: str) -> str:
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {self.openrouter_api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": "meta-llama/llama-3.1-70b-instruct:free",  # Бесплатная модель
        "messages": [
            {"role": "system", "content": "Ты эксперт по анализу стартапов."},
            {"role": "user", "content": prompt},
        ],
    }
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(url, json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"]
```

### 2. Hugging Face Inference API

**Бесплатные лимиты:**
- Полностью бесплатно
- Может быть медленнее

**Как подключить:**

1. Зарегистрируйся на https://huggingface.co/
2. Получи токен: Settings → Access Tokens
3. Используй модель: `meta-llama/Meta-Llama-3-70B-Instruct`

### 3. Локальная LLM (Ollama)

**Преимущества:**
- Полностью бесплатно
- Без лимитов
- Работает оффлайн

**Недостатки:**
- Нужен мощный компьютер (16GB+ RAM)
- Медленнее облачных API

**Как подключить:**

1. Установи Ollama: https://ollama.ai/
2. Скачай модель: `ollama pull llama3`
3. Запусти: `ollama serve`
4. Используй локальный API: `http://localhost:11434`

---

## 🔍 Альтернативы для поиска (вместо Serper)

### 1. DuckDuckGo (БЕСПЛАТНО)

**Преимущества:**
- Полностью бесплатно
- Без регистрации
- Без лимитов

**Как подключить:**

1. Установи библиотеку:
```bash
pip install duckduckgo-search
```

2. В `services/ai_parser.py` добавь:

```python
from duckduckgo_search import DDGS

async def _search_with_duckduckgo(self, query: str, num_results: int) -> List[Dict]:
    """Поиск через DuckDuckGo (бесплатно, без лимитов)."""
    try:
        with DDGS() as ddgs:
            results = []
            for r in ddgs.text(query, max_results=num_results):
                results.append({
                    "title": r.get("title", ""),
                    "snippet": r.get("body", ""),
                    "link": r.get("href", ""),
                })
            return results
    except Exception as e:
        logger.error(f"Ошибка при поиске через DuckDuckGo: {e}")
        return []
```

3. В методе `search_startups` используй DuckDuckGo:

```python
async def search_startups(self, query: str, num_results: int = 10) -> List[Dict]:
    return await self._search_with_duckduckgo(query, num_results)
```

### 2. Bing Search API

**Бесплатные лимиты:**
- 1000 запросов/месяц бесплатно

**Как подключить:**

1. Зарегистрируйся на https://www.microsoft.com/en-us/bing/apis/bing-web-search-api
2. Получи API ключ
3. Используй endpoint: `https://api.bing.microsoft.com/v7.0/search`

### 3. Парсинг RSS лент (БЕЗ API)

**Преимущества:**
- Полностью бесплатно
- Прямой доступ к источникам
- Актуальная информация

**Источники RSS:**
- TechCrunch: `https://techcrunch.com/feed/`
- Y Combinator: `https://news.ycombinator.com/rss`
- Product Hunt: `https://www.producthunt.com/feed`

**Как подключить:**

1. Установи библиотеку:
```bash
pip install feedparser
```

2. Создай `services/rss_parser.py`:

```python
import feedparser
from typing import List, Dict

async def parse_rss_feeds() -> List[Dict]:
    """Парсит RSS ленты стартап-сайтов."""
    feeds = [
        "https://techcrunch.com/tag/startups/feed/",
        "https://news.ycombinator.com/rss",
    ]
    
    results = []
    for feed_url in feeds:
        feed = feedparser.parse(feed_url)
        for entry in feed.entries[:10]:  # Берем 10 последних
            results.append({
                "title": entry.get("title", ""),
                "snippet": entry.get("summary", ""),
                "link": entry.get("link", ""),
            })
    
    return results
```

---

## 🎯 Рекомендуемая бесплатная конфигурация

### Вариант 1: Полностью бесплатно (без регистраций)

```env
# AI анализ - локально через Ollama
# Поиск - DuckDuckGo (без API ключа)
```

**Плюсы:**
- ✅ Полностью бесплатно
- ✅ Без лимитов
- ✅ Работает всегда

**Минусы:**
- ⚠️ Нужен мощный компьютер для Ollama
- ⚠️ Медленнее облачных API

### Вариант 2: Бесплатные API (с регистрацией)

```env
GROQ_API_KEY=...  # 14,400 запросов/день
SERPER_API_KEY=...  # 2,500 запросов/месяц
```

**Плюсы:**
- ✅ Быстро
- ✅ Качественные результаты
- ✅ Достаточно для личного использования

**Минусы:**
- ⚠️ Есть лимиты (но их хватит)

### Вариант 3: Гибридный (РЕКОМЕНДУЕТСЯ)

```env
# AI анализ - Groq (бесплатно, быстро)
# Поиск - DuckDuckGo (бесплатно, без лимитов)
GROQ_API_KEY=...
```

**Плюсы:**
- ✅ Быстрый AI анализ
- ✅ Безлимитный поиск
- ✅ Не нужен мощный компьютер

**Минусы:**
- ⚠️ Нужна регистрация в Groq

---

## 📊 Сравнение вариантов

| Вариант | AI | Поиск | Стоимость | Скорость | Лимиты |
|---------|-------|--------|-----------|----------|--------|
| **Текущий** | Groq | Serper | 0₽ | ⚡️⚡️⚡️ | 14K/день |
| **DuckDuckGo** | Groq | DDG | 0₽ | ⚡️⚡️ | Нет |
| **Ollama** | Ollama | DDG | 0₽ | ⚡️ | Нет |
| **OpenRouter** | OpenRouter | DDG | 0₽ | ⚡️⚡️ | Зависит |
| **RSS** | Groq | RSS | 0₽ | ⚡️⚡️⚡️ | Нет |

---

## 🔧 Как переключиться на бесплатные альтернативы

### Шаг 1: Выбери вариант

Рекомендую **Вариант 3** (Groq + DuckDuckGo):
- Быстрый AI анализ
- Безлимитный поиск
- Простая настройка

### Шаг 2: Установи зависимости

```bash
pip install duckduckgo-search
```

### Шаг 3: Измени код

В `services/ai_parser.py` замени метод `search_startups`:

```python
async def search_startups(self, query: str, num_results: int = 10) -> List[Dict]:
    """Ищет стартапы через DuckDuckGo (бесплатно)."""
    return await self._search_with_duckduckgo(query, num_results)

async def _search_with_duckduckgo(self, query: str, num_results: int) -> List[Dict]:
    """Поиск через DuckDuckGo."""
    from duckduckgo_search import DDGS
    
    try:
        with DDGS() as ddgs:
            results = []
            for r in ddgs.text(query, max_results=num_results):
                results.append({
                    "title": r.get("title", ""),
                    "snippet": r.get("body", ""),
                    "link": r.get("href", ""),
                })
            return results
    except Exception as e:
        logger.error(f"Ошибка при поиске через DuckDuckGo: {e}")
        return []
```

### Шаг 4: Обнови .env

Убери `SERPER_API_KEY` и `GOOGLE_API_KEY` - они больше не нужны!

```env
TELEGRAM_BOT_TOKEN=...
USER_ID=...
GROQ_API_KEY=...
# SERPER_API_KEY не нужен!
```

### Шаг 5: Перезапусти бота

```bash
python bot.py
```

---

## 💡 Советы по оптимизации

### Если превышаешь лимиты Groq:

1. **Уменьши количество стартапов:**
```python
DAILY_DIGEST_COUNT = 3  # Вместо 5
```

2. **Кэшируй результаты:**
```python
# Сохраняй проанализированные стартапы в БД
# Не анализируй повторно
```

3. **Используй несколько API ключей:**
```python
# Создай несколько аккаунтов Groq
# Ротируй ключи
```

### Если поиск работает медленно:

1. **Используй RSS вместо поиска:**
- Быстрее
- Более релевантные результаты
- Прямой доступ к источникам

2. **Кэшируй результаты поиска:**
- Сохраняй в БД
- Обновляй раз в день

---

## 🎯 Итоговая рекомендация

**Для начала:**
- Используй **Groq + Serper** (текущая конфигурация)
- Лимитов хватит на месяцы использования

**Если лимиты закончились:**
- Переключись на **Groq + DuckDuckGo**
- Полностью бесплатно, без лимитов

**Для production:**
- Используй **RSS парсинг**
- Самый надежный вариант
- Не зависит от внешних API

---

## 📞 Нужна помощь?

Если не получается настроить альтернативы - создай issue в GitHub!

---

**Помни: Все предложенные варианты полностью бесплатны! 🎉**




