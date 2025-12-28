from datetime import datetime, timedelta
from typing import List, Dict, Optional
import pytz
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_

from bot.database.models import User, Task, Week, Month, Season

class PlannerService:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def get_today_tasks(self, user_id: int) -> List[Task]:
        """Получить задачи на сегодня"""
        today = datetime.now().date()
        
        stmt = select(Task).where(
            and_(
                Task.user_id == user_id,
                Task.due_date >= datetime.combine(today, datetime.min.time()),
                Task.due_date <= datetime.combine(today, datetime.max.time()),
                Task.is_completed == False
            )
        ).order_by(Task.priority, Task.due_date)
        
        result = await self.session.execute(stmt)
        return result.scalars().all()
    
    async def get_week_tasks(self, user_id: int) -> Dict[str, List[Task]]:
        """Получить задачи на неделю, сгруппированные по дням"""
        today = datetime.now().date()
        week_start = today - timedelta(days=today.weekday())
        week_end = week_start + timedelta(days=6)
        
        stmt = select(Task).where(
            and_(
                Task.user_id == user_id,
                Task.due_date >= datetime.combine(week_start, datetime.min.time()),
                Task.due_date <= datetime.combine(week_end, datetime.max.time()),
                Task.is_completed == False
            )
        ).order_by(Task.due_date, Task.priority)
        
        result = await self.session.execute(stmt)
        tasks = result.scalars().all()
        
        # Группируем по дням
        grouped = {}
        for task in tasks:
            day_key = task.due_date.strftime("%Y-%m-%d")
            if day_key not in grouped:
                grouped[day_key] = []
            grouped[day_key].append(task)
        
        return grouped
    
    async def create_month_plan(self, user_id: int, month_data: Dict) -> Month:
        """Создать план на месяц"""
        user = await self.session.get(User, user_id)
        season = await self.session.get(Season, user.current_season_id)
        
        # Создаем месяц
        today = datetime.now()
        month = Month(
            season_id=season.id,
            name=month_data.get('name', today.strftime("%B %Y")),
            year=today.year,
            month_number=today.month,
            monthly_theme=month_data.get('theme'),
            focus_categories=month_data.get('categories', []),
            rituals=month_data.get('rituals', []),
            reading_list=month_data.get('books', []),
            start_date=datetime(today.year, today.month, 1),
            end_date=datetime(today.year, today.month, 1) + timedelta(days=31)
        )
        
        self.session.add(month)
        await self.session.commit()
        
        # Создаем недели месяца
        await self._create_weeks_for_month(month)
        
        return month
    
    async def _create_weeks_for_month(self, month: Month):
        """Создать недели для месяца"""
        start_date = month.start_date
        week_num = 1
        
        while start_date < month.end_date:
            week_end = start_date + timedelta(days=6)
            if week_end > month.end_date:
                week_end = month.end_date
            
            week = Week(
                month_id=month.id,
                week_number=week_num,
                start_date=start_date,
                end_date=week_end
            )
            
            self.session.add(week)
            week_num += 1
            start_date = week_end + timedelta(days=1)
        
        await self.session.commit()
    
    async def add_task(self, user_id: int, task_data: Dict) -> Task:
        """Добавить новую задачу"""
        # Определяем неделю для задачи
        due_date = task_data['due_date']
        stmt = select(Week).where(
            and_(
                Week.start_date <= due_date,
                Week.end_date >= due_date
            )
        )
        result = await self.session.execute(stmt)
        week = result.scalar_one_or_none()
        
        task = Task(
            user_id=user_id,
            week_id=week.id if week else None,
            title=task_data['title'],
            description=task_data.get('description'),
            category=task_data.get('category'),
            priority=task_data.get('priority', 2),
            due_date=due_date,
            is_recurring=task_data.get('is_recurring', False),
            recurrence_rule=task_data.get('recurrence_rule')
        )
        
        self.session.add(task)
        await self.session.commit()
        
        return task