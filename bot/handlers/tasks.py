import telebot
from telebot import types
from datetime import datetime, timedelta
from bot.database.db_session import get_session
from bot.database.models import Task, User
from bot.keyboards.main_menu import get_categories_keyboard, get_priority_keyboard, get_main_keyboard

def register_task_handlers(bot):
    
    @bot.message_handler(func=lambda message: message.text == "➕ Задача")
    def add_task_start(message):
        bot.send_message(
            message.chat.id,
            "📝 *Добавление задачи*\n\n"
            "Напишите название задачи:",
            parse_mode="Markdown",
            reply_markup=types.ReplyKeyboardRemove()
        )
        bot.register_next_step_handler(message, process_task_title)
    
    def process_task_title(message):
        # Сохраняем данные задачи
        bot.user_data = bot.user_data or {}
        bot.user_data[message.chat.id] = {
            'task': {
                'title': message.text,
                'step': 'category'
            }
        }
        
        bot.send_message(
            message.chat.id,
            "Выберите категорию задачи:",
            reply_markup=get_categories_keyboard()
        )
    
    @bot.message_handler(func=lambda message: 
                        bot.user_data.get(message.chat.id, {}).get('task', {}).get('step') == 'category' 
                        and message.text in [
                            "✅ Комфорт", "🧠 Развитие", "🎨 Креатив", 
                            "📚 Чтение", "💪 Польза", "🏃 Здоровье",
                            "💰 Финансы", "👥 Отношения"
                        ])
    def process_task_category(message):
        chat_id = message.chat.id
        user_data = bot.user_data.get(chat_id, {})
        
        if 'task' not in user_data:
            bot.send_message(chat_id, "❌ Начните добавление задачи сначала")
            return
        
        user_data['task']['category'] = message.text
        user_data['task']['step'] = 'priority'
        bot.user_data[chat_id] = user_data
        
        bot.send_message(
            chat_id,
            "Выберите приоритет задачи:",
            reply_markup=get_priority_keyboard()
        )
    
    @bot.message_handler(func=lambda message: 
                        bot.user_data.get(message.chat.id, {}).get('task', {}).get('step') == 'priority' 
                        and message.text in ["🔴 Высокий", "🟡 Средний", "🟢 Низкий"])
    def process_task_priority(message):
        chat_id = message.chat.id
        user_data = bot.user_data.get(chat_id, {})
        
        if 'task' not in user_data:
            bot.send_message(chat_id, "❌ Начните добавление задачи сначала")
            return
        
        priority_map = {
            "🔴 Высокий": 1,
            "🟡 Средний": 2,
            "🟢 Низкий": 3
        }
        
        user_data['task']['priority'] = priority_map.get(message.text, 2)
        user_data['task']['step'] = 'date'
        bot.user_data[chat_id] = user_data
        
        bot.send_message(
            chat_id,
            "📅 *Укажите срок выполнения*\n\n"
            "Формат: ДД.ММ.ГГГГ или:\n"
            "• сегодня\n"
            "• завтра\n"
            "• через 3 дня\n"
            "• понедельник\n\n"
            "Пример: 25.12.2024",
            parse_mode="Markdown",
            reply_markup=types.ReplyKeyboardRemove()
        )
        
        bot.register_next_step_handler(message, process_task_date)
    
    def process_task_date(message):
        chat_id = message.chat.id
        user_data = bot.user_data.get(chat_id, {})
        
        if 'task' not in user_data:
            bot.send_message(chat_id, "❌ Начните добавление задачи сначала")
            return
        
        date_str = message.text.lower()
        today = datetime.now()
        
        try:
            if date_str == 'сегодня':
                due_date = today
            elif date_str == 'завтра':
                due_date = today + timedelta(days=1)
            elif date_str.startswith('через'):
                try:
                    days = int(date_str.split()[1])
                    due_date = today + timedelta(days=days)
                except:
                    due_date = today + timedelta(days=1)
            elif date_str in ['понедельник', 'вторник', 'среда', 'четверг', 'пятница', 'суббота', 'воскресенье']:
                # Находим ближайший день недели
                days_ahead = ['понедельник', 'вторник', 'среда', 'четверг', 'пятница', 'суббота', 'воскресенье']
                target_day = days_ahead.index(date_str)
                current_day = today.weekday()
                days_delta = (target_day - current_day) % 7
                if days_delta == 0:
                    days_delta = 7  # Следующая неделя
                due_date = today + timedelta(days=days_delta)
            else:
                # Пытаемся распарсить дату
                due_date = datetime.strptime(date_str, "%d.%m.%Y")
            
            user_data['task']['due_date'] = due_date
            bot.user_data[chat_id] = user_data
            
            # Сохраняем задачу в БД
            save_task_to_db(bot, chat_id, user_data['task'])
            
        except Exception as e:
            print(f"❌ Ошибка парсинга даты: {e}")
            bot.send_message(
                chat_id,
                "❌ Не удалось распознать дату. Используйте формат ДД.ММ.ГГГГ",
                reply_markup=get_main_keyboard()
            )
            
            # Очищаем данные
            if chat_id in bot.user_data:
                del bot.user_data[chat_id]
    
    def save_task_to_db(bot, chat_id, task_data):
        session = get_session()
        try:
            user = session.query(User).filter_by(telegram_id=chat_id).first()
            if not user:
                bot.send_message(chat_id, "❌ Пользователь не найден")
                return
            
            task = Task(
                user_id=user.id,
                title=task_data['title'],
                category=task_data.get('category'),
                priority=task_data.get('priority', 2),
                due_date=task_data.get('due_date', datetime.now())
            )
            
            session.add(task)
            session.commit()
            
            # Формируем сообщение об успехе
            due_date_str = task.due_date.strftime("%d.%m.%Y") if task.due_date else "Не указан"
            priority_text = {1: "🔴 Высокий", 2: "🟡 Средний", 3: "🟢 Низкий"}.get(task.priority, "🟡 Средний")
            
            response = f"""✅ *Задача добавлена!*

📌 *{task.title}*

🏷️ *Категория:* {task.category or 'Не указана'}
🎯 *Приоритет:* {priority_text}
📅 *Срок:* {due_date_str}

Задача сохранена в системе."""
            
            bot.send_message(
                chat_id,
                response,
                parse_mode="Markdown",
                reply_markup=get_main_keyboard()
            )
            
            print(f"✅ Задача добавлена для пользователя {chat_id}")
            
        except Exception as e:
            print(f"❌ Ошибка сохранения задачи: {e}")
            bot.send_message(
                chat_id,
                "❌ Ошибка при сохранении задачи",
                reply_markup=get_main_keyboard()
            )
        finally:
            session.close()
            
            # Очищаем временные данные
            if chat_id in bot.user_data:
                del bot.user_data[chat_id]
    
    @bot.message_handler(func=lambda message: message.text == "📅 Сегодня")
    def show_today_tasks(message):
        session = get_session()
        try:
            user = session.query(User).filter_by(telegram_id=message.chat.id).first()
            if not user:
                bot.send_message(message.chat.id, "❌ Пользователь не найден. Используйте /start")
                return
            
            today = datetime.now().date()
            tasks = session.query(Task).filter(
                Task.user_id == user.id,
                Task.due_date >= datetime.combine(today, datetime.min.time()),
                Task.due_date <= datetime.combine(today, datetime.max.time()),
                Task.is_completed == False
            ).order_by(Task.priority, Task.due_date).all()
            
            if tasks:
                response = f"📅 *Задачи на {today.strftime('%d.%m.%Y')}*\n\n"
                
                # Группируем задачи по категориям
                tasks_by_category = {}
                for task in tasks:
                    category = task.category or "📋 Без категории"
                    if category not in tasks_by_category:
                        tasks_by_category[category] = []
                    tasks_by_category[category].append(task)
                
                for category, category_tasks in tasks_by_category.items():
                    response += f"*{category}:*\n"
                    for task in category_tasks:
                        status = "✅" if task.is_completed else "⏳"
                        priority_icon = {1: "🔴", 2: "🟡", 3: "🟢"}.get(task.priority, "🟡")
                        response += f"{status} {priority_icon} {task.title}\n"
                    response += "\n"
                
                response += f"*Всего задач:* {len(tasks)}\n"
                response += "*Для отметки выполнения используйте:* /done номер"
                
            else:
                response = f"🎉 *На {today.strftime('%d.%m.%Y')} задач нет!*\n\n"
                response += "Добавьте задачи через '➕ Задача'\n"
                response += "Или посмотрите задачи на неделю через '📊 Неделя'"
            
            bot.send_message(message.chat.id, response, parse_mode="Markdown")
            
        except Exception as e:
            print(f"❌ Ошибка показа задач: {e}")
            bot.send_message(message.chat.id, "❌ Ошибка при получении задач")
        finally:
            session.close()