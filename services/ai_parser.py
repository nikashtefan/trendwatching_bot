"""
AI-парсер для поиска и анализа стартапов.

Использует бесплатные API для получения информации о стартапах.
"""

import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional

import httpx

from config import (
    GROQ_API_KEY,
    SERPER_API_KEY,
    GOOGLE_API_KEY,
    GOOGLE_CSE_ID,
    KEYWORDS,
    MIN_FUNDING_STAGE,
)

logger = logging.getLogger(__name__)


class AIStartupParser:
    """Парсер стартапов с использованием AI."""
    
    def __init__(self):
        self.groq_api_key = GROQ_API_KEY
        self.serper_api_key = SERPER_API_KEY
        self.google_api_key = GOOGLE_API_KEY
        self.google_cse_id = GOOGLE_CSE_ID
        
    async def search_startups(self, query: str, num_results: int = 10) -> List[Dict]:
        """Ищет стартапы через поисковый API."""
        if self.serper_api_key:
            return await self._search_with_serper(query, num_results)
        elif self.google_api_key and self.google_cse_id:
            return await self._search_with_google(query, num_results)
        else:
            logger.warning("Нет доступных API для поиска")
            return []
    
    async def _search_with_serper(self, query: str, num_results: int) -> List[Dict]:
        """Поиск через Serper API (бесплатно 2500 запросов/месяц)."""
        url = "https://google.serper.dev/search"
        headers = {
            "X-API-KEY": self.serper_api_key,
            "Content-Type": "application/json",
        }
        payload = {
            "q": query,
            "num": num_results,
        }
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(url, json=payload, headers=headers)
                response.raise_for_status()
                data = response.json()
                
                results = []
                for item in data.get("organic", []):
                    results.append({
                        "title": item.get("title", ""),
                        "snippet": item.get("snippet", ""),
                        "link": item.get("link", ""),
                    })
                
                return results
        except Exception as e:
            logger.error(f"Ошибка при поиске через Serper: {e}")
            return []
    
    async def _search_with_google(self, query: str, num_results: int) -> List[Dict]:
        """Поиск через Google Custom Search API (бесплатно 100 запросов/день)."""
        url = "https://www.googleapis.com/customsearch/v1"
        params = {
            "key": self.google_api_key,
            "cx": self.google_cse_id,
            "q": query,
            "num": min(num_results, 10),  # Google CSE максимум 10 за запрос
        }
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(url, params=params)
                response.raise_for_status()
                data = response.json()
                
                results = []
                for item in data.get("items", []):
                    results.append({
                        "title": item.get("title", ""),
                        "snippet": item.get("snippet", ""),
                        "link": item.get("link", ""),
                    })
                
                return results
        except Exception as e:
            logger.error(f"Ошибка при поиске через Google CSE: {e}")
            return []
    
    async def analyze_startup_with_ai(self, startup_data: Dict) -> Optional[Dict]:
        """Анализирует стартап с помощью AI (Groq)."""
        if not self.groq_api_key:
            logger.warning("GROQ_API_KEY не установлен, пропускаем AI анализ")
            return None
        
        prompt = self._build_analysis_prompt(startup_data)
        
        try:
            analysis = await self._call_groq_api(prompt)
            return self._parse_ai_response(analysis)
        except Exception as e:
            logger.error(f"Ошибка при анализе стартапа через AI: {e}")
            return None
    
    def _build_analysis_prompt(self, startup_data: Dict) -> str:
        """Создает промпт для анализа стартапа."""
        title = startup_data.get("title", "")
        snippet = startup_data.get("snippet", "")
        link = startup_data.get("link", "")
        
        prompt = f"""Проанализируй информацию о стартапе и верни структурированный JSON ответ.

Информация о стартапе:
Заголовок: {title}
Описание: {snippet}
Ссылка: {link}

Верни JSON со следующими полями:
{{
    "name": "название стартапа",
    "description": "краткое описание (1-2 предложения)",
    "country": "страна",
    "city": "город (если известен)",
    "update_type": "тип обновления (funding/yc_winner/award/launch/other)",
    "update_description": "описание обновления",
    "funding_stage": "стадия инвестиций (pre-seed/seed/series-a/series-b/series-c/series-d+/unknown)",
    "funding_amount": число или null (в USD),
    "tech_category": "категория (AI/ML, SaaS, FinTech, HealthTech, EdTech, E-commerce, Marketplace, Developer Tools, Productivity, Other)",
    "tech_maturity": "зрелость технологии (new - новая технология стала возможна недавно / emerging - развивающаяся / established - устоявшаяся / mature - зрелая старая модель)",
    "tech_description": "описание используемой технологии (1 предложение)",
    "russia_potential": true/false (можно ли повторить на российском рынке),
    "russia_potential_reason": "причина почему можно/нельзя повторить в России",
    
    "russia_analysis": {{
        "market_size_usd": число или null (размер рынка в России в USD млн),
        "market_growth": "low/medium/high (темп роста рынка)",
        "market_type": "blue_ocean/red_ocean (синий океан - мало конкурентов, красный - много)",
        "competitors_count": число (количество конкурентов в РФ, 0-10+),
        "competitors_strength": "none/weak/medium/strong (сила конкурентов)",
        "competitors_examples": ["название конкурента 1", "название конкурента 2", "название конкурента 3"] (топ-3 конкурента или похожих компаний в РФ),
        "implementation_complexity": "low/medium/high (сложность реализации)",
        "team_size_needed": число (размер команды для MVP),
        "time_to_mvp_months": число (время до MVP в месяцах),
        "estimated_budget_usd": число (примерный бюджет в USD тысяч),
        "tech_availability": "available/partial/unavailable (доступность технологий в РФ)",
        "regulatory_risks": "none/low/medium/high (регуляторные риски)",
        "unique_advantage": "что можно сделать лучше чем оригинал для РФ рынка",
        "similar_startups": ["ссылка 1", "ссылка 2", "ссылка 3"] (топ-3 ссылки на похожие стартапы или статьи),
        "rating": число от 0 до 30 (итоговый рейтинг привлекательности для РФ)
    }},
    
    "is_valid": true/false (это действительно стартап с инвестициями seed+ или важным достижением?)
}}

ВАЖНО: Будь реалистичным в оценках для российского рынка. Учитывай специфику РФ.

Верни ТОЛЬКО валидный JSON, без дополнительного текста."""
        
        return prompt
    
    async def _call_groq_api(self, prompt: str) -> str:
        """Вызывает Groq API для анализа."""
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.groq_api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": "llama-3.3-70b-versatile",  # Бесплатная модель
            "messages": [
                {
                    "role": "system",
                    "content": "Ты эксперт по анализу стартапов. Отвечай только валидным JSON.",
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            "temperature": 0.3,
            "max_tokens": 1000,
        }
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()
            
            return data["choices"][0]["message"]["content"]
    
    def _parse_ai_response(self, response: str) -> Optional[Dict]:
        """Парсит ответ от AI."""
        try:
            # Убираем markdown форматирование если есть
            response = response.strip()
            if response.startswith("```json"):
                response = response[7:]
            if response.startswith("```"):
                response = response[3:]
            if response.endswith("```"):
                response = response[:-3]
            response = response.strip()
            
            data = json.loads(response)
            
            # Проверяем валидность
            if not data.get("is_valid", False):
                logger.info(f"Стартап не прошел валидацию: {data.get('name')}")
                return None
            
            return data
        except json.JSONDecodeError as e:
            logger.error(f"Ошибка парсинга JSON от AI: {e}\nОтвет: {response}")
            return None
    
    async def fetch_daily_startups(self, count: int = 10) -> List[Dict]:
        """Получает дневную подборку стартапов."""
        logger.info(f"Начинаем поиск {count} стартапов...")
        
        # Формируем поисковые запросы
        queries = self._build_search_queries()
        
        all_results = []
        for query in queries[:3]:  # Ограничиваем количество запросов
            logger.info(f"Поиск по запросу: {query}")
            results = await self.search_startups(query, num_results=5)
            all_results.extend(results)
            
            if len(all_results) >= count * 2:  # Берем с запасом
                break
        
        logger.info(f"Найдено {len(all_results)} результатов поиска")
        
        # Анализируем с помощью AI
        analyzed_startups = []
        for result in all_results:
            if len(analyzed_startups) >= count:
                break
            
            logger.info(f"Анализируем: {result.get('title')}")
            analysis = await self.analyze_startup_with_ai(result)
            
            if analysis:
                # Добавляем исходную ссылку
                analysis["source_url"] = result.get("link")
                analysis["source_name"] = self._extract_source_name(result.get("link", ""))
                analyzed_startups.append(analysis)
                logger.info(f"✓ Добавлен стартап: {analysis.get('name')}")
        
        logger.info(f"Итого проанализировано: {len(analyzed_startups)} стартапов")
        return analyzed_startups
    
    def _build_search_queries(self) -> List[str]:
        """Создает поисковые запросы для стартапов."""
        today = datetime.now()
        date_range = (today - timedelta(days=7)).strftime("%Y-%m-%d")
        
        queries = [
            f"startup seed funding after:{date_range}",
            f"startup series A funding after:{date_range}",
            f"Y Combinator startup after:{date_range}",
            f"AI startup funding after:{date_range}",
            f"SaaS startup investment after:{date_range}",
        ]
        
        return queries
    
    def _extract_source_name(self, url: str) -> str:
        """Извлекает название источника из URL."""
        try:
            from urllib.parse import urlparse
            domain = urlparse(url).netloc
            # Убираем www. и берем основное имя
            domain = domain.replace("www.", "")
            return domain.split(".")[0].capitalize()
        except Exception:
            return "Unknown"


# Singleton instance
startup_parser = AIStartupParser()

