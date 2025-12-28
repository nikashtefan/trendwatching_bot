#!/usr/bin/env python
"""
Тестовый скрипт для проверки парсинга стартапов
Работает БЕЗ запуска бота - просто тестирует поиск и AI анализ
"""

import asyncio
import sys
from services.ai_parser import startup_parser

async def test_parsing():
    print("🔍 Тестирую парсинг стартапов...")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print()
    
    try:
        # Пробуем найти стартапы
        print("1️⃣ Ищу стартапы через поисковый API...")
        startups = await startup_parser.fetch_daily_startups(count=2)
        
        if not startups:
            print("❌ Не удалось найти стартапы")
            print()
            print("Возможные причины:")
            print("1. API ключи не работают (проверь .env)")
            print("2. Превышен лимит API")
            print("3. Нет новых стартапов за последние 7 дней")
            return
        
        print(f"✅ Найдено {len(startups)} стартапов!")
        print()
        print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        print()
        
        # Показываем каждый стартап
        for i, startup in enumerate(startups, 1):
            print(f"🚀 СТАРТАП #{i}")
            print(f"Название: {startup.get('name')}")
            print(f"Страна: {startup.get('country')}")
            print(f"Категория: {startup.get('tech_category')}")
            print(f"Стадия: {startup.get('funding_stage')}")
            
            russia_analysis = startup.get('russia_analysis', {})
            if russia_analysis:
                print(f"Рейтинг для РФ: {russia_analysis.get('rating', 0)}/30")
                print(f"Тип рынка: {russia_analysis.get('market_type', 'unknown')}")
                print(f"Конкуренты: {russia_analysis.get('competitors_count', 0)}")
            
            print()
            print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
            print()
        
        print("✅ ПАРСИНГ РАБОТАЕТ!")
        print()
        print("Проблема НЕ в парсинге, а в том что бот запущен где-то еще.")
        print("Найди где запущен бот и останови его!")
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_parsing())


