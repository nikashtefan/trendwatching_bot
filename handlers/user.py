"""
Handlers для пользовательских команд.
"""

import logging
from typing import Optional

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from database import AsyncSessionLocal
from database.crud import (
    get_or_create_user,
    get_unsent_startups,
    add_to_favorites,
    remove_from_favorites,
    get_user_favorites,
    is_favorite,
    create_digest_log,
    mark_startups_as_sent,
)
from database.models import Startup, FundingStage, TechMaturity
from services.ai_parser import startup_parser

logger = logging.getLogger(__name__)


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /start."""
    user = update.effective_user
    
    async with AsyncSessionLocal() as session:
        await get_or_create_user(
            session,
            telegram_id=user.id,
            username=user.username,
            first_name=user.first_name,
            last_name=user.last_name,
        )
    
    welcome_text = """🚀 <b>Добро пожаловать в Startup Scout!</b>

Я буду присылать тебе ежедневные дайджесты с самыми интересными стартапами, которые:
• Получили инвестиции (seed и выше)
• Победили в акселераторах (YC, Techstars и др.)
• Получили важные награды и признание

<b>Для каждого стартапа я покажу:</b>
📍 Откуда стартап и что делает
💰 Какие новости/инвестиции
🔬 Насколько новая технология
🇷🇺 Можно ли повторить в России

<b>Доступные команды:</b>
/digest - Получить свежий дайджест стартапов
/favorites - Посмотреть избранные стартапы
/help - Помощь

Дайджесты будут приходить автоматически каждый день в 9:00 МСК ⏰"""
    
    await update.message.reply_text(
        welcome_text,
        parse_mode="HTML",
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /help."""
    help_text = """📚 <b>Помощь по боту Startup Scout</b>

<b>Команды:</b>
/start - Начать работу с ботом
/digest - Получить свежий дайджест стартапов
/favorites - Посмотреть избранные стартапы
/help - Показать эту справку

<b>Как пользоваться:</b>
1️⃣ Получай ежедневные дайджесты автоматически
2️⃣ Нажимай ❤️ чтобы добавить стартап в избранное
3️⃣ Смотри избранное через /favorites
4️⃣ Переходи по ссылкам для подробной информации

<b>О стартапах:</b>
• Показываю только стартапы с подтвержденными инвестициями (seed+)
• Анализирую новизну технологии
• Помечаю те, что можно повторить в России 🇷🇺

Вопросы? Пиши @your_username"""
    
    await update.message.reply_text(
        help_text,
        parse_mode="HTML",
    )


async def digest_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /digest - отправляет дайджест стартапов."""
    user = update.effective_user
    
    await update.message.reply_text("🔍 Ищу свежие стартапы для тебя...")
    
    try:
        async with AsyncSessionLocal() as session:
            # Получаем пользователя
            db_user = await get_or_create_user(
                session,
                telegram_id=user.id,
                username=user.username,
            )
            
            # Проверяем есть ли неотправленные стартапы в БД
            startups = await get_unsent_startups(session, limit=5)
            
            if not startups:
                # Если нет, парсим новые
                await update.message.reply_text(
                    "📡 Парсю новые стартапы... Это может занять минуту."
                )
                
                # Парсим новые стартапы
                from database.crud import create_startup
                
                parsed_data = await startup_parser.fetch_daily_startups(count=5)
                
                if not parsed_data:
                    await update.message.reply_text(
                        "😔 К сожалению, не удалось найти новые стартапы. "
                        "Попробуй позже или проверь настройки API ключей."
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
                await update.message.reply_text(
                    f"🎯 Нашел {len(startups)} интересных стартапов!\n"
                )
                
                for startup in startups:
                    await send_startup_card(update, context, startup, user.id)
                
                # Логируем отправку
                startup_ids = [s.id for s in startups]
                await create_digest_log(session, db_user.id, startup_ids)
                await mark_startups_as_sent(session, startup_ids)
            else:
                await update.message.reply_text(
                    "🤷‍♂️ Пока нет новых стартапов. Попробуй позже!"
                )
    
    except Exception as e:
        logger.error(f"Ошибка при отправке дайджеста: {e}", exc_info=True)
        await update.message.reply_text(
            "❌ Произошла ошибка при получении дайджеста. Попробуй позже."
        )


async def send_startup_card(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    startup: Startup,
    user_id: int,
) -> None:
    """Отправляет улучшенную карточку стартапа с анализом для России."""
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
    
    # Эмодзи для рейтинга
    rating = startup.russia_rating or 0
    stars = "⭐" * min(5, (rating + 5) // 6)  # 0-30 -> 0-5 звезд
    
    # Формируем основную часть карточки
    text = f"""🚀 <b>{startup.name}</b>

📍 {startup.country or 'Unknown'}{f', {startup.city}' if startup.city else ''}

<b>📰 События:</b>
{startup.update_description or 'Новый стартап'}

<b>💡 О продукте:</b>
{startup.description or 'Нет описания'}

<b>📊 Категория:</b> {startup.tech_category or 'Other'}
<b>💰 Стадия:</b> {startup.funding_stage.upper()} {funding_text}

<b>🔬 Технология:</b> {tech_emoji.get(startup.tech_maturity, '❓')} {startup.tech_maturity.capitalize()}
{startup.tech_description or ''}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
    
    # Добавляем детальный анализ для России
    if startup.russia_potential:
        text += f"\n🇷🇺 <b>АНАЛИЗ ДЛЯ РОССИЙСКОГО РЫНКА</b>\n\n"
        text += f"<b>Оценка привлекательности:</b> {stars} ({rating}/30)\n\n"
        
        # Потенциал рынка
        if startup.russia_market_size:
            growth_emoji = {"low": "📉", "medium": "📊", "high": "📈"}.get(startup.russia_market_growth or "", "📊")
            text += f"💰 <b>Потенциал рынка в РФ:</b>\n"
            text += f"   • Размер: ${startup.russia_market_size:.0f} млн {growth_emoji}\n"
            
            # Синий/красный океан
            if startup.russia_market_type:
                ocean_emoji = "🌊" if startup.russia_market_type == "blue_ocean" else "🔴"
                ocean_text = "Синий океан (мало конкурентов)" if startup.russia_market_type == "blue_ocean" else "Красный океан (высокая конкуренция)"
                text += f"   • Тип рынка: {ocean_emoji} {ocean_text}\n"
            
            # Конкуренты
            if startup.russia_competitors_count is not None:
                comp_emoji = "✅" if startup.russia_competitors_count < 3 else "⚠️" if startup.russia_competitors_count < 7 else "❌"
                comp_strength = {"none": "нет", "weak": "слабые", "medium": "средние", "strong": "сильные"}.get(startup.russia_competitors_strength or "", "")
                text += f"   • Конкуренты: {startup.russia_competitors_count} ({comp_strength}) {comp_emoji}\n"
                
                # Примеры конкурентов
                if startup.russia_competitors_examples:
                    import json
                    try:
                        competitors = json.loads(startup.russia_competitors_examples)
                        if competitors:
                            text += f"   • Примеры: {', '.join(competitors[:3])}\n"
                    except:
                        pass
                text += "\n"
        
        # Сложность реализации
        if startup.russia_implementation_complexity:
            complexity_emoji = {"low": "✅", "medium": "⚠️", "high": "❌"}.get(startup.russia_implementation_complexity, "")
            complexity_text = {"low": "НИЗКАЯ", "medium": "СРЕДНЯЯ", "high": "ВЫСОКАЯ"}.get(startup.russia_implementation_complexity, "")
            text += f"🎯 <b>Сложность реализации:</b> {complexity_text} {complexity_emoji}\n"
            
            if startup.russia_team_size:
                text += f"   • Команда: {startup.russia_team_size} чел.\n"
            if startup.russia_time_to_mvp:
                text += f"   • Время до MVP: {startup.russia_time_to_mvp} мес.\n"
            if startup.russia_budget:
                text += f"   • Бюджет: от ${startup.russia_budget:.0f}K\n"
            
            # Доступность технологий
            if startup.russia_tech_availability:
                tech_avail_emoji = {"available": "✅", "partial": "⚠️", "unavailable": "❌"}.get(startup.russia_tech_availability, "")
                tech_avail_text = {"available": "доступны", "partial": "частично доступны", "unavailable": "недоступны"}.get(startup.russia_tech_availability, "")
                text += f"   • Технологии: {tech_avail_text} {tech_avail_emoji}\n\n"
        
        # Риски
        if startup.russia_regulatory_risks:
            risks_emoji = {"none": "✅", "low": "✅", "medium": "⚠️", "high": "❌"}.get(startup.russia_regulatory_risks, "")
            risks_text = {"none": "нет", "low": "низкие", "medium": "средние", "high": "высокие"}.get(startup.russia_regulatory_risks, "")
            text += f"⚠️ <b>Регуляторные риски:</b> {risks_text} {risks_emoji}\n\n"
        
        # Уникальное преимущество
        if startup.russia_unique_advantage:
            text += f"🎁 <b>Уникальное преимущество для РФ:</b>\n{startup.russia_unique_advantage}\n\n"
        
        # Причина
        if startup.russia_potential_reason:
            text += f"💡 <b>Вывод:</b> {startup.russia_potential_reason}\n\n"
        
        # Похожие стартапы
        if startup.russia_similar_startups:
            import json
            try:
                similar = json.loads(startup.russia_similar_startups)
                if similar:
                    text += f"🔗 <b>Похожие стартапы/статьи:</b>\n"
                    for i, link in enumerate(similar[:3], 1):
                        text += f"   {i}. {link}\n"
            except:
                pass
    else:
        text += f"\n❌ <b>Не подходит для российского рынка</b>\n"
        if startup.russia_potential_reason:
            text += f"{startup.russia_potential_reason}\n"
    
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
    
    # Проверяем, в избранном ли уже
    async with AsyncSessionLocal() as session:
        db_user = await get_or_create_user(session, telegram_id=user_id)
        in_favorites = await is_favorite(session, db_user.id, startup.id)
    
    # Кнопка лайка
    like_emoji = "💔" if in_favorites else "❤️"
    like_text = "Убрать из избранного" if in_favorites else "Добавить в избранное"
    buttons.append([
        InlineKeyboardButton(
            f"{like_emoji} {like_text}",
            callback_data=f"fav_{startup.id}"
        )
    ])
    
    reply_markup = InlineKeyboardMarkup(buttons)
    
    await update.effective_message.reply_text(
        text,
        parse_mode="HTML",
        reply_markup=reply_markup,
    )


async def favorites_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /favorites - показывает избранные стартапы."""
    user = update.effective_user
    
    async with AsyncSessionLocal() as session:
        db_user = await get_or_create_user(
            session,
            telegram_id=user.id,
            username=user.username,
        )
        
        favorites = await get_user_favorites(session, db_user.id, limit=20)
        
        if not favorites:
            await update.message.reply_text(
                "💔 У тебя пока нет избранных стартапов.\n\n"
                "Добавляй стартапы в избранное нажимая ❤️ под карточками!"
            )
            return
        
        await update.message.reply_text(
            f"⭐️ <b>Твои избранные стартапы ({len(favorites)}):</b>\n",
            parse_mode="HTML",
        )
        
        for fav in favorites:
            startup = fav.startup
            await send_startup_card(update, context, startup, user.id)


async def favorite_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик нажатия на кнопку избранного."""
    query = update.callback_query
    await query.answer()
    
    user = query.from_user
    startup_id = int(query.data.split("_")[1])
    
    async with AsyncSessionLocal() as session:
        db_user = await get_or_create_user(
            session,
            telegram_id=user.id,
            username=user.username,
        )
        
        # Проверяем, в избранном ли уже
        in_favorites = await is_favorite(session, db_user.id, startup_id)
        
        if in_favorites:
            # Удаляем из избранного
            await remove_from_favorites(session, db_user.id, startup_id)
            await query.answer("💔 Удалено из избранного")
            new_text = "❤️ Добавить в избранное"
        else:
            # Добавляем в избранное
            await add_to_favorites(session, db_user.id, startup_id)
            await query.answer("❤️ Добавлено в избранное!")
            new_text = "💔 Убрать из избранного"
        
        # Обновляем кнопку
        keyboard = query.message.reply_markup.inline_keyboard
        for row in keyboard:
            for button in row:
                if button.callback_data and button.callback_data.startswith("fav_"):
                    button.text = new_text
        
        await query.edit_message_reply_markup(
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

