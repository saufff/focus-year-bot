from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship, declarative_base
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    telegram_id = Column(Integer, unique=True, nullable=False)
    username = Column(String(100))
    first_name = Column(String(100))
    last_name = Column(String(100))
    timezone = Column(String(50), default='Europe/Moscow')
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    seasons = relationship("Season", back_populates="user", cascade="all, delete-orphan")
    tasks = relationship("Task", back_populates="user", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<User {self.telegram_id}>"

class Season(Base):
    __tablename__ = 'seasons'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    
    # Season info
    name = Column(String(100))
    year = Column(Integer)
    season_number = Column(Integer)  # 1-4
    
    # NO-BRAINROT fields
    main_goal = Column(Text)
    seasonal_missions = Column(JSON)  # Список миссий
    habits = Column(JSON)            # Список привычек
    
    # Dates
    start_date = Column(DateTime)
    end_date = Column(DateTime)
    
    # Progress
    is_active = Column(Boolean, default=True)
    
    # Relationships
    user = relationship("User", back_populates="seasons")
    months = relationship("Month", back_populates="season", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Season {self.name}>"

class Month(Base):
    __tablename__ = 'months'
    
    id = Column(Integer, primary_key=True)
    season_id = Column(Integer, ForeignKey('seasons.id'))
    
    # Month info
    name = Column(String(100))
    year = Column(Integer)
    month_number = Column(Integer)  # 1-12
    
    # NO-BRAINROT fields
    monthly_theme = Column(String(200))
    focus_categories = Column(JSON)  # Категории-ощущения
    rituals = Column(JSON)           # Ритуалы
    reading_list = Column(JSON)      # Список книг
    
    # Relationships
    season = relationship("Season", back_populates="months")
    curriculum_items = relationship("CurriculumItem", back_populates="month", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Month {self.name} {self.year}>"

class CurriculumItem(Base):
    __tablename__ = 'curriculum_items'
    
    id = Column(Integer, primary_key=True)
    month_id = Column(Integer, ForeignKey('months.id'))
    
    # Curriculum info
    subject = Column(String(200))  # Название "предмета"
    description = Column(Text)
    weekly_plan = Column(JSON)  # План по неделям
    current_week = Column(Integer, default=1)
    
    # Progress
    completed_items = Column(JSON)  # Выполненные пункты
    is_active = Column(Boolean, default=True)
    
    # Relationships
    month = relationship("Month", back_populates="curriculum_items")
    
    def __repr__(self):
        return f"<Curriculum {self.subject}>"

class Task(Base):
    __tablename__ = 'tasks'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    
    # Task info
    title = Column(String(500), nullable=False)
    description = Column(Text)
    category = Column(String(50))
    priority = Column(Integer, default=2)  # 1-высокий, 2-средний, 3-низкий
    
    # Dates
    due_date = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
    
    # Status
    is_completed = Column(Boolean, default=False)
    
    # Relationships
    user = relationship("User", back_populates="tasks")
    
    def __repr__(self):
        return f"<Task '{self.title}'>"