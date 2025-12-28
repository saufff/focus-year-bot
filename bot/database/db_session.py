from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
import os
from bot.config import config

# Создаем синхронный движок SQLite
engine = create_engine(config.DATABASE_URL, echo=True)

# Создаем фабрику сессий
Session = scoped_session(sessionmaker(bind=engine))

def init_db():
    """Инициализация базы данных"""
    from .models import Base
    Base.metadata.create_all(bind=engine)
    print("✅ База данных инициализирована")

def get_session():
    """Получить сессию БД"""
    return Session()