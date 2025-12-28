import json
import os
from datetime import datetime, timedelta
from pathlib import Path
import sqlite3
import atexit

class Storage:
    def __init__(self, user_id=None):
        # Используем абсолютный путь в папке проекта
        self.data_dir = Path(__file__).parent.parent / "data"
        self.data_dir.mkdir(exist_ok=True)
        
        if user_id:
            self.user_id = user_id
            self.file_path = self.data_dir / f"user_{user_id}.json"
            self.load_or_create()
    
    def load_or_create(self):
        """Загрузить или создать файл данных пользователя"""
        try:
            if self.file_path.exists():
                with open(self.file_path, 'r', encoding='utf-8') as f:
                    self.data = json.load(f)
            else:
                self.data = self.get_default_data()
                self.save()
        except Exception as e:
            print(f"Ошибка загрузки данных: {e}")
            self.data = self.get_default_data()
    
    # ... остальной код без изменений ...
    
    def get_default_data(self):
        """Получить данные по умолчанию"""
        today = datetime.now()
        end_date = today + timedelta(days=90)
        
        return {
            'user': {
                'id': self.user_id,
                'created': datetime.now().isoformat(),
                'timezone': 'Asia/Yekaterinburg'
            },
            'season': {
                'name': 'Осень 2024',
                'number': 3,
                'year': 2024,
                'start_date': today.isoformat(),
                'end_date': end_date.isoformat(),
                'goal': '',
                'missions': [],
                'habits': [],
                'is_setup': False
            },
            'month': {
                'theme': '',
                'focus_categories': [],
                'rituals': [],
                'reading_list': []
            },
            'curriculum': {
                'subject': '',
                'description': '',
                'weekly_plan': [],
                'current_week': 1,
                'resources': []
            },
            'tasks': [],
            'settings': {
                'timezone': 'Asia/Yekaterinburg',
                'enable_notifications': True,
                'notification_time': '09:00'
            }
        }
    
    def save(self):
        """Сохранить данные в файл"""
        with open(self.file_path, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)
    
    def update_season(self, **kwargs):
        """Обновить данные сезона"""
        for key, value in kwargs.items():
            self.data['season'][key] = value
        self.save()
    
    def update_month(self, **kwargs):
        """Обновить данные месяца"""
        for key, value in kwargs.items():
            self.data['month'][key] = value
        self.save()
    
    def update_curriculum(self, **kwargs):
        """Обновить учебный план"""
        for key, value in kwargs.items():
            self.data['curriculum'][key] = value
        self.save()
    
    def add_task(self, task):
        """Добавить задачу"""
        if 'tasks' not in self.data:
            self.data['tasks'] = []
        
        # Добавляем ID если нет
        if 'id' not in task:
            task['id'] = len(self.data['tasks']) + 1
        
        self.data['tasks'].append(task)
        self.save()
    
    def get_tasks_for_date(self, date_str):
        """Получить задачи на определенную дату"""
        try:
            target_date = datetime.strptime(date_str, "%d.%m.%Y")
            
            tasks_for_date = []
            for task in self.data.get('tasks', []):
                if 'due_date' in task:
                    task_date = datetime.fromisoformat(task['due_date'])
                    if task_date.date() == target_date.date():
                        tasks_for_date.append(task)
            
            return tasks_for_date
        except:
            return []
    
    def get_all_tasks(self):
        """Получить все задачи"""
        return self.data.get('tasks', [])
    
    def complete_task(self, task_id):
        """Отметить задачу как выполненную"""
        for task in self.data.get('tasks', []):
            if task.get('id') == task_id:
                task['completed'] = True
                task['completed_at'] = datetime.now().isoformat()
                self.save()
                return True
        return False
    
    def get_stats(self):
        """Получить статистику"""
        tasks = self.data.get('tasks', [])
        completed = sum(1 for t in tasks if t.get('completed', False))
        total = len(tasks)
        
        return {
            'total_tasks': total,
            'completed_tasks': completed,
            'completion_rate': (completed * 100 // total) if total > 0 else 0
        }