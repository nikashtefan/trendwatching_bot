"""
SQLAlchemy модели для Startup Scout Bot.
"""

from datetime import datetime
from enum import Enum
from typing import Optional

from sqlalchemy import (
    BigInteger,
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    Float,
)
from sqlalchemy.ext.asyncio import AsyncAttrs
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(AsyncAttrs, DeclarativeBase):
    """Базовый класс для всех моделей."""
    pass


class FundingStage(str, Enum):
    """Стадии инвестиций."""
    PRE_SEED = "pre-seed"
    SEED = "seed"
    SERIES_A = "series-a"
    SERIES_B = "series-b"
    SERIES_C = "series-c"
    SERIES_D_PLUS = "series-d+"
    UNKNOWN = "unknown"


class TechMaturity(str, Enum):
    """Зрелость технологии."""
    NEW = "new"  # Новая технология, стала возможна недавно
    EMERGING = "emerging"  # Развивающаяся технология
    ESTABLISHED = "established"  # Устоявшаяся технология
    MATURE = "mature"  # Зрелая/старая технология


class User(Base):
    """Модель пользователя бота."""
    
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True)
    telegram_id = Column(BigInteger, unique=True, nullable=False, index=True)
    username = Column(String(255), nullable=True)
    first_name = Column(String(255), nullable=True)
    last_name = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    # Настройки пользователя
    digest_time = Column(String(5), default="09:00")  # Время получения дайджеста
    digest_count = Column(Integer, default=5)  # Количество стартапов в дайджесте
    
    # Связи
    favorites = relationship("Favorite", back_populates="user", cascade="all, delete-orphan")
    
    def __repr__(self) -> str:
        return f"<User(id={self.id}, telegram_id={self.telegram_id}, username={self.username})>"


class Startup(Base):
    """Модель стартапа."""
    
    __tablename__ = "startups"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    country = Column(String(100), nullable=True)
    city = Column(String(100), nullable=True)
    
    # Информация об обновлении
    update_type = Column(String(100), nullable=True)  # "funding", "yc_winner", "award", etc.
    update_description = Column(Text, nullable=True)
    
    # Финансирование
    funding_stage = Column(String(50), default=FundingStage.UNKNOWN.value)
    funding_amount = Column(Float, nullable=True)  # В USD
    funding_currency = Column(String(10), default="USD")
    funding_date = Column(DateTime, nullable=True)
    
    # Технология
    tech_category = Column(String(100), nullable=True)
    tech_maturity = Column(String(50), default=TechMaturity.ESTABLISHED.value)
    tech_description = Column(Text, nullable=True)
    
    # Потенциал для России
    russia_potential = Column(Boolean, default=False)
    russia_potential_reason = Column(Text, nullable=True)
    
    # Детальный анализ для России
    russia_market_size = Column(Float, nullable=True)  # Размер рынка в USD млн
    russia_market_growth = Column(String(20), nullable=True)  # low/medium/high
    russia_market_type = Column(String(20), nullable=True)  # blue_ocean/red_ocean
    russia_competitors_count = Column(Integer, nullable=True)  # Количество конкурентов
    russia_competitors_strength = Column(String(20), nullable=True)  # none/weak/medium/strong
    russia_competitors_examples = Column(Text, nullable=True)  # JSON список конкурентов
    russia_implementation_complexity = Column(String(20), nullable=True)  # low/medium/high
    russia_team_size = Column(Integer, nullable=True)  # Размер команды
    russia_time_to_mvp = Column(Integer, nullable=True)  # Месяцев до MVP
    russia_budget = Column(Float, nullable=True)  # Бюджет в USD тысяч
    russia_tech_availability = Column(String(20), nullable=True)  # available/partial/unavailable
    russia_regulatory_risks = Column(String(20), nullable=True)  # none/low/medium/high
    russia_unique_advantage = Column(Text, nullable=True)  # Уникальное преимущество
    russia_similar_startups = Column(Text, nullable=True)  # JSON список похожих стартапов
    russia_rating = Column(Integer, nullable=True)  # Рейтинг 0-30
    
    # Источники
    source_url = Column(String(500), nullable=True)
    source_name = Column(String(255), nullable=True)
    
    # Метаданные
    created_at = Column(DateTime, default=datetime.utcnow)
    parsed_at = Column(DateTime, default=datetime.utcnow)
    is_sent = Column(Boolean, default=False)  # Отправлен ли в дайджесте
    sent_at = Column(DateTime, nullable=True)
    
    # Связи
    favorites = relationship("Favorite", back_populates="startup", cascade="all, delete-orphan")
    
    def __repr__(self) -> str:
        return f"<Startup(id={self.id}, name={self.name}, funding_stage={self.funding_stage})>"


class Favorite(Base):
    """Модель избранного стартапа."""
    
    __tablename__ = "favorites"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    startup_id = Column(Integer, ForeignKey("startups.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    notes = Column(Text, nullable=True)  # Личные заметки пользователя
    
    # Связи
    user = relationship("User", back_populates="favorites")
    startup = relationship("Startup", back_populates="favorites")
    
    def __repr__(self) -> str:
        return f"<Favorite(id={self.id}, user_id={self.user_id}, startup_id={self.startup_id})>"


class DigestLog(Base):
    """Лог отправленных дайджестов."""
    
    __tablename__ = "digest_logs"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    sent_at = Column(DateTime, default=datetime.utcnow)
    startups_count = Column(Integer, default=0)
    startup_ids = Column(Text, nullable=True)  # JSON список ID стартапов
    
    def __repr__(self) -> str:
        return f"<DigestLog(id={self.id}, user_id={self.user_id}, sent_at={self.sent_at})>"



