"""
Планировщик для автоматической отправки дайджестов.
"""

import logging
from datetime import datetime

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from telegram.ext import Application

from config import DIGEST_SEND_TIME, USER_ID
from database import AsyncSessionLocal
from database.crud import (
    get_unsent_startups,
    create_digest_log,
    mark_startups_as_sent,
    get_user_by_telegram_id,
)
from services.ai_parser import startup_parser

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler(timezone="Europe/Moscow")


async def send_daily_digest(application: Application) -> None:
    """Отправляет ежедневный дайджест стартапов."""
    logger.info("🔔 Начинаем отправку ежедневного дайджеста...")
    
    try:
        if not USER_ID:
            logger.warning("USER_ID не установлен, пропускаем отправку дайджеста")
            return
        
        async with AsyncSessionLocal() as session:
            # Получаем пользователя
            user = await get_user_by_telegram_id(session, USER_ID)
            if not user:
                logger.warning(f"Пользователь с ID {USER_ID} не найден в БД")
                return
            
            # Проверяем есть ли неотправленные стартапы
            startups = await get_unsent_startups(session, limit=5)
            
            if not startups:
                logger.info("Нет неотправленных стартапов, парсим новые...")
                
                # Парсим новые стартапы
                from database.crud import create_startup
                
                parsed_data = await startup_parser.fetch_daily_startups(count=5)
                
                if not parsed_data:
                    logger.warning("Не удалось спарсить новые стартапы")
                    # Отправляем уведомление пользователю
                    await application.bot.send_message(
                        chat_id=USER_ID,
                        text="😔 Сегодня не удалось найти новые стартапы. "
                        "Попробую снова завтра!",
                    )
                    return
                
                # Сохраняем в БД
                import json
                for data in parsed_data:
                    russia_analysis = data.get("russia_analysis", {})
                    startup = await create_startup(
                        session,
                        name=data.get("name", "Unknown"),
                        description=data.get("description"),
                        country=data.get("country"),
                        city=data.get("city"),
                        update_type=data.get("update_type"),
                        update_description=data.get("update_description"),
                        funding_stage=data.get("funding_stage", "unknown"),
                        funding_amount=data.get("funding_amount"),
                        tech_category=data.get("tech_category"),
                        tech_maturity=data.get("tech_maturity", "established"),
                        tech_description=data.get("tech_description"),
                        russia_potential=data.get("russia_potential", False),
                        russia_potential_reason=data.get("russia_potential_reason"),
                        # Новые поля анализа для России
                        russia_market_size=russia_analysis.get("market_size_usd"),
                        russia_market_growth=russia_analysis.get("market_growth"),
                        russia_market_type=russia_analysis.get("market_type"),
                        russia_competitors_count=russia_analysis.get("competitors_count"),
                        russia_competitors_strength=russia_analysis.get("competitors_strength"),
                        russia_competitors_examples=json.dumps(russia_analysis.get("competitors_examples", []), ensure_ascii=False) if russia_analysis.get("competitors_examples") else None,
                        russia_implementation_complexity=russia_analysis.get("implementation_complexity"),
                        russia_team_size=russia_analysis.get("team_size_needed"),
                        russia_time_to_mvp=russia_analysis.get("time_to_mvp_months"),
                        russia_budget=russia_analysis.get("estimated_budget_usd"),
                        russia_tech_availability=russia_analysis.get("tech_availability"),
                        russia_regulatory_risks=russia_analysis.get("regulatory_risks"),
                        russia_unique_advantage=russia_analysis.get("unique_advantage"),
                        russia_similar_startups=json.dumps(russia_analysis.get("similar_startups", []), ensure_ascii=False) if russia_analysis.get("similar_startups") else None,
                        russia_rating=russia_analysis.get("rating"),
                        source_url=data.get("source_url"),
                        source_name=data.get("source_name"),
                    )
                    startups.append(startup)
            
            # Отправляем стартапы
            if startups:
                await application.bot.send_message(
                    chat_id=USER_ID,
                    text=f"🌅 <b>Доброе утро! Твой дайджест стартапов готов</b>\n\n"
                    f"Сегодня нашел {len(startups)} интересных стартапов:",
                    parse_mode="HTML",
                )
                
                for startup in startups:
                    await send_startup_card_scheduled(application, USER_ID, startup)
                
                # Логируем отправку
                startup_ids = [s.id for s in startups]
                await create_digest_log(session, user.id, startup_ids)
                await mark_startups_as_sent(session, startup_ids)
                
                logger.info(f"✅ Дайджест из {len(startups)} стартапов отправлен")
            else:
                logger.warning("Нет стартапов для отправки")
    
    except Exception as e:
        logger.error(f"Ошибка при отправке дайджеста: {e}", exc_info=True)


async def send_startup_card_scheduled(
    application: Application,
    user_id: int,
    startup,
) -> None:
    """Отправляет карточку стартапа (для планировщика)."""
    from telegram import InlineKeyboardButton, InlineKeyboardMarkup
    
    # Форматируем сумму инвестиций
    funding_text = ""
    if startup.funding_amount:
        amount_m = startup.funding_amount / 1_000_000
        funding_text = f"💰 ${amount_m:.1f}M"
    
    # Эмодзи для зрелости технологии
    tech_emoji = {
        "new": "🆕",
        "emerging": "📈",
        "established": "✅",
        "mature": "🏛",
    }
    
    # Формируем текст карточки
    text = f"""🚀 <b>{startup.name}</b>

📍 {startup.country or 'Unknown'}{f', {startup.city}' if startup.city else ''}

<b>Что случилось:</b>
{startup.update_description or 'Новый стартап'}

<b>О продукте:</b>
{startup.description or 'Нет описания'}

<b>Категория:</b> {startup.tech_category or 'Other'}
<b>Стадия:</b> {startup.funding_stage.upper()} {funding_text}

<b>Технология:</b> {tech_emoji.get(startup.tech_maturity, '❓')} {startup.tech_maturity.capitalize()}
{startup.tech_description or ''}
"""
    
    # Добавляем информацию о потенциале для России
    if startup.russia_potential:
        text += f"\n🇷🇺 <b>Можно повторить в России!</b>\n{startup.russia_potential_reason or ''}"
    
    # Создаем кнопки
    buttons = []
    
    # Кнопка со ссылкой на источник
    if startup.source_url:
        buttons.append([
            InlineKeyboardButton(
                f"🔗 Читать на {startup.source_name or 'сайте'}",
                url=startup.source_url
            )
        ])
    
    # Кнопка лайка
    buttons.append([
        InlineKeyboardButton(
            "❤️ Добавить в избранное",
            callback_data=f"fav_{startup.id}"
        )
    ])
    
    reply_markup = InlineKeyboardMarkup(buttons)
    
    await application.bot.send_message(
        chat_id=user_id,
        text=text,
        parse_mode="HTML",
        reply_markup=reply_markup,
    )


def setup_scheduler(application: Application) -> None:
    """Настраивает планировщик задач."""
    # Парсим время отправки
    hour, minute = map(int, DIGEST_SEND_TIME.split(":"))
    
    # Добавляем задачу отправки дайджеста
    scheduler.add_job(
        send_daily_digest,
        CronTrigger(hour=hour, minute=minute),
        args=[application],
        id="daily_digest",
        replace_existing=True,
        name="Ежедневная отправка дайджеста стартапов",
    )
    
    logger.info(f"✅ Планировщик настроен: дайджест будет отправляться в {DIGEST_SEND_TIME} МСК")
    
    # Запускаем планировщик
    scheduler.start()

