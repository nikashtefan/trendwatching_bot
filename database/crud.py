"""
CRUD операции для работы с базой данных.
"""

from datetime import datetime
from typing import List, Optional

from sqlalchemy import select, desc, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from database.models import User, Startup, Favorite, DigestLog


# ==================== USER CRUD ====================

async def get_or_create_user(
    session: AsyncSession,
    telegram_id: int,
    username: Optional[str] = None,
    first_name: Optional[str] = None,
    last_name: Optional[str] = None,
) -> User:
    """Получает или создает пользователя."""
    stmt = select(User).where(User.telegram_id == telegram_id)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()
    
    if not user:
        user = User(
            telegram_id=telegram_id,
            username=username,
            first_name=first_name,
            last_name=last_name,
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)
    
    return user


async def get_user_by_telegram_id(
    session: AsyncSession,
    telegram_id: int,
) -> Optional[User]:
    """Получает пользователя по Telegram ID."""
    stmt = select(User).where(User.telegram_id == telegram_id)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()


# ==================== STARTUP CRUD ====================

async def create_startup(
    session: AsyncSession,
    **kwargs,
) -> Startup:
    """Создает новый стартап."""
    startup = Startup(**kwargs)
    session.add(startup)
    await session.commit()
    await session.refresh(startup)
    return startup


async def get_startup_by_id(
    session: AsyncSession,
    startup_id: int,
) -> Optional[Startup]:
    """Получает стартап по ID."""
    stmt = select(Startup).where(Startup.id == startup_id)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()


async def get_unsent_startups(
    session: AsyncSession,
    limit: int = 10,
) -> List[Startup]:
    """Получает неотправленные стартапы."""
    stmt = (
        select(Startup)
        .where(Startup.is_sent == False)
        .order_by(desc(Startup.parsed_at))
        .limit(limit)
    )
    result = await session.execute(stmt)
    return list(result.scalars().all())


async def mark_startups_as_sent(
    session: AsyncSession,
    startup_ids: List[int],
) -> None:
    """Помечает стартапы как отправленные."""
    stmt = select(Startup).where(Startup.id.in_(startup_ids))
    result = await session.execute(stmt)
    startups = result.scalars().all()
    
    for startup in startups:
        startup.is_sent = True
        startup.sent_at = datetime.utcnow()
    
    await session.commit()


async def search_startups(
    session: AsyncSession,
    query: Optional[str] = None,
    tech_category: Optional[str] = None,
    funding_stage: Optional[str] = None,
    russia_potential: Optional[bool] = None,
    limit: int = 50,
) -> List[Startup]:
    """Поиск стартапов по параметрам."""
    stmt = select(Startup)
    
    conditions = []
    if query:
        conditions.append(
            (Startup.name.ilike(f"%{query}%")) |
            (Startup.description.ilike(f"%{query}%"))
        )
    if tech_category:
        conditions.append(Startup.tech_category == tech_category)
    if funding_stage:
        conditions.append(Startup.funding_stage == funding_stage)
    if russia_potential is not None:
        conditions.append(Startup.russia_potential == russia_potential)
    
    if conditions:
        stmt = stmt.where(and_(*conditions))
    
    stmt = stmt.order_by(desc(Startup.parsed_at)).limit(limit)
    
    result = await session.execute(stmt)
    return list(result.scalars().all())


# ==================== FAVORITE CRUD ====================

async def add_to_favorites(
    session: AsyncSession,
    user_id: int,
    startup_id: int,
    notes: Optional[str] = None,
) -> Favorite:
    """Добавляет стартап в избранное."""
    # Проверяем, не добавлен ли уже
    stmt = select(Favorite).where(
        and_(
            Favorite.user_id == user_id,
            Favorite.startup_id == startup_id,
        )
    )
    result = await session.execute(stmt)
    existing = result.scalar_one_or_none()
    
    if existing:
        return existing
    
    favorite = Favorite(
        user_id=user_id,
        startup_id=startup_id,
        notes=notes,
    )
    session.add(favorite)
    await session.commit()
    await session.refresh(favorite)
    return favorite


async def remove_from_favorites(
    session: AsyncSession,
    user_id: int,
    startup_id: int,
) -> bool:
    """Удаляет стартап из избранного."""
    stmt = select(Favorite).where(
        and_(
            Favorite.user_id == user_id,
            Favorite.startup_id == startup_id,
        )
    )
    result = await session.execute(stmt)
    favorite = result.scalar_one_or_none()
    
    if favorite:
        await session.delete(favorite)
        await session.commit()
        return True
    return False


async def get_user_favorites(
    session: AsyncSession,
    user_id: int,
    limit: int = 50,
) -> List[Favorite]:
    """Получает избранные стартапы пользователя."""
    stmt = (
        select(Favorite)
        .options(selectinload(Favorite.startup))
        .where(Favorite.user_id == user_id)
        .order_by(desc(Favorite.created_at))
        .limit(limit)
    )
    result = await session.execute(stmt)
    return list(result.scalars().all())


async def is_favorite(
    session: AsyncSession,
    user_id: int,
    startup_id: int,
) -> bool:
    """Проверяет, добавлен ли стартап в избранное."""
    stmt = select(Favorite).where(
        and_(
            Favorite.user_id == user_id,
            Favorite.startup_id == startup_id,
        )
    )
    result = await session.execute(stmt)
    return result.scalar_one_or_none() is not None


# ==================== DIGEST LOG CRUD ====================

async def create_digest_log(
    session: AsyncSession,
    user_id: int,
    startup_ids: List[int],
) -> DigestLog:
    """Создает запись о отправленном дайджесте."""
    import json
    
    log = DigestLog(
        user_id=user_id,
        startups_count=len(startup_ids),
        startup_ids=json.dumps(startup_ids),
    )
    session.add(log)
    await session.commit()
    await session.refresh(log)
    return log


async def get_user_digest_history(
    session: AsyncSession,
    user_id: int,
    limit: int = 30,
) -> List[DigestLog]:
    """Получает историю дайджестов пользователя."""
    stmt = (
        select(DigestLog)
        .where(DigestLog.user_id == user_id)
        .order_by(desc(DigestLog.sent_at))
        .limit(limit)
    )
    result = await session.execute(stmt)
    return list(result.scalars().all())

