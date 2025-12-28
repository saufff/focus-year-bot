import telebot
from telebot import types
import json
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv
from bot.storage import Storage  # Теперь импорт корректный

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")
if not TOKEN:
    TOKEN = os.environ.get("BOT_TOKEN")  # Для Render
    
bot = telebot.TeleBot(TOKEN)

# Хранилище данных пользователей
user_storages = {}

def get_storage(user_id):
    """Получить хранилище данных пользователя"""
    if user_id not in user_storages:
        user_storages[user_id] = Storage(user_id)
    return user_storages[user_id]

@bot.message_handler(commands=['start'])
def start_command(message):
    user_id = message.chat.id
    storage = get_storage(user_id)
    
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    
    if not storage.data['season']['is_setup']:
        markup.add(types.KeyboardButton("🎯 Начать настройку"))
    else:
        markup.add(
            types.KeyboardButton("📅 Сегодня"),
            types.KeyboardButton("📊 Неделя"),
            types.KeyboardButton("📈 Месяц"),
            types.KeyboardButton("🌱 Мой сезон"),
            types.KeyboardButton("📚 Curriculum"),
            types.KeyboardButton("➕ Задача"),
            types.KeyboardButton("⚙️ Настройки")
        )
    
    bot.send_message(
        user_id,
        "🎯 *FocusYearBot - система NO-BRAINROT*\n\n"
        "Добро пожаловать! Я помогу организовать твой год по системе:\n\n"
        "🌱 *4 сезона по 90 дней*\n"
        "📋 Сезонные миссии\n"
        "🎭 Фокус на ощущениях\n"
        "📚 Учебные планы\n"
        "🔄 Новые ритуалы\n"
        "🏆 Еженедельные награды\n\n"
        "Выбери действие:",
        parse_mode="Markdown",
        reply_markup=markup
    )

@bot.message_handler(func=lambda message: message.text == "🎯 Начать настройку")
@bot.message_handler(commands=['setup'])
def setup_command(message):
    user_id = message.chat.id
    storage = get_storage(user_id)
    
    # Сбрасываем состояние настройки
    storage.data['setup_state'] = {'step': 1}
    storage.save()
    
    season = storage.data['season']
    
    bot.send_message(
        user_id,
        f"🔧 *Настройка системы NO-BRAINROT*\n\n"
        f"*Сезон:* {season['name']}\n"
        f"*Период:* 90 дней\n\n"
        "*Шаг 1/6: Главная цель сезона*\n"
        "Чего ты хочешь достичь за эти 90 дней?\n\n"
        "Примеры:\n"
        "• Стать дисциплинированнее\n"
        "• Погрузиться в тему здоровья\n"
        "• Освоить новое хобби\n"
        "• Улучшить навыки в работе\n\n"
        "*Напиши свою цель:*",
        parse_mode="Markdown",
        reply_markup=types.ReplyKeyboardRemove()
    )
    bot.register_next_step_handler(message, process_goal)

def process_goal(message):
    user_id = message.chat.id
    storage = get_storage(user_id)
    
    storage.update_season(goal=message.text)
    storage.data['setup_state'] = {'step': 2}
    storage.save()
    
    bot.send_message(
        user_id,
        f"🎯 *Цель принята: {message.text}*\n\n"
        "*Шаг 2/6: Сезонные миссии*\n"
        "Что конкретно ты сделаешь для этой цели?\n"
        "Напиши 3-5 пунктов (каждый с новой строки):\n\n"
        "*Пример:*\n"
        "1. Читать 30 минут в день\n"
        "2. Медитировать 10 минут утром\n"
        "3. Проходить 1 урок курса ежедневно\n"
        "4. Писать отчет о прогрессе каждую неделю",
        parse_mode="Markdown"
    )
    bot.register_next_step_handler(message, process_missions)

def process_missions(message):
    user_id = message.chat.id
    storage = get_storage(user_id)
    
    missions = [m.strip() for m in message.text.split('\n') if m.strip()]
    storage.update_season(missions=missions)
    storage.data['setup_state'] = {'step': 3}
    storage.save()
    
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    habits = [
        "📚 Чтение 30 мин/день",
        "💻 Кодинг 1 час/день", 
        "🧘 Медитация 10 мин/день",
        "🏃 Спорт 30 мин/день",
        "🎨 Творчество 30 мин/день",
        "📓 Ведение дневника",
        "💧 Пить 2л воды/день",
        "🌅 Ранний подъем"
    ]
    for habit in habits:
        markup.add(types.KeyboardButton(habit))
    markup.add(types.KeyboardButton("Пропустить"))
    
    bot.send_message(
        user_id,
        "✅ *Миссии записаны!*\n\n"
        "*Шаг 3/6: Привычки для трекинга*\n"
        "Какие ежедневные привычки будешь отслеживать?\n"
        "Выбери 2-3 привычки или напиши свои:",
        parse_mode="Markdown",
        reply_markup=markup
    )
    bot.register_next_step_handler(message, process_habits)

def process_habits(message):
    user_id = message.chat.id
    storage = get_storage(user_id)
    
    if message.text != "Пропустить":
        habits = [message.text] if message.text.startswith("📚") or message.text.startswith("💻") else [message.text]
        storage.update_season(habits=habits)
    
    storage.data['setup_state'] = {'step': 4}
    storage.save()
    
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    categories = [
        "🧠 Развитие", 
        "💪 Польза", 
        "📚 Чтение", 
        "🎨 Креатив",
        "✅ Комфорт", 
        "👥 Отношения",
        "💰 Финансы",
        "🏃 Здоровье"
    ]
    for cat in categories:
        markup.add(types.KeyboardButton(cat))
    
    bot.send_message(
        user_id,
        "*Шаг 4/6: Фокус первого месяца*\n"
        "На каких ощущениях сфокусируешься в этом месяце?\n\n"
        "Выбери 2-3 категории (можно несколько сообщений):",
        parse_mode="Markdown",
        reply_markup=markup
    )
    
    storage.data['temp_categories'] = []
    storage.save()
    
    bot.register_next_step_handler(message, process_categories_step1)

def process_categories_step1(message):
    user_id = message.chat.id
    storage = get_storage(user_id)
    
    if 'temp_categories' not in storage.data:
        storage.data['temp_categories'] = []
    
    if message.text not in storage.data['temp_categories']:
        storage.data['temp_categories'].append(message.text)
        storage.save()
    
    if len(storage.data['temp_categories']) < 2:
        bot.send_message(
            user_id,
            f"Выбрано: {', '.join(storage.data['temp_categories'])}\n"
            f"Выбери еще одну категорию:"
        )
        bot.register_next_step_handler(message, process_categories_step1)
    else:
        storage.update_month(focus_categories=storage.data['temp_categories'])
        
        markup = types.ReplyKeyboardRemove()
        bot.send_message(
            user_id,
            f"✅ *Категории выбраны: {', '.join(storage.data['temp_categories'])}*\n\n"
            "*Шаг 5/6: Учебный план (Curriculum)*\n"
            "Какую тему хочешь изучить в этом месяце?\n\n"
            "Примеры:\n"
            "• Основы Python\n"
            "• Искусство закваски\n"
            "• Финансовая грамотность\n"
            "• Основы нейробиологии\n\n"
            "*Напиши название:*",
            parse_mode="Markdown",
            reply_markup=markup
        )
        bot.register_next_step_handler(message, process_curriculum_subject)

def process_curriculum_subject(message):
    user_id = message.chat.id
    storage = get_storage(user_id)
    
    storage.update_curriculum(subject=message.text)
    storage.data['setup_state'] = {'step': 5}
    storage.save()
    
    bot.send_message(
        user_id,
        f"📚 *Учебный план: {message.text}*\n\n"
        "*Шаг 6/6: Ритуалы вместо скроллинга*\n"
        "Какие новые ритуалы внедришь вместо соцсетей?\n\n"
        "Примеры:\n"
        "• Утренний кофе с обучающим видео\n"
        "• 10 страниц книги вместо TikTok\n"
        "• Вечерняя прогулка без телефона\n\n"
        "Напиши 1-2 ритуала:"
    )
    bot.register_next_step_handler(message, complete_setup)

def complete_setup(message):
    user_id = message.chat.id
    storage = get_storage(user_id)
    
    rituals = [r.strip() for r in message.text.split('\n') if r.strip()]
    storage.update_month(rituals=rituals)
    storage.update_season(is_setup=True)
    
    # Очищаем временные данные
    if 'temp_categories' in storage.data:
        del storage.data['temp_categories']
    if 'setup_state' in storage.data:
        del storage.data['setup_state']
    storage.save()
    
    # Формируем итоговое сообщение
    season = storage.data['season']
    month = storage.data['month']
    curriculum = storage.data['curriculum']
    
    start_date = datetime.fromisoformat(season['start_date']).strftime('%d.%m.%Y')
    end_date = datetime.fromisoformat(season['end_date']).strftime('%d.%m.%Y')
    
    response = f"""🎉 *Настройка системы NO-BRAINROT завершена!*

*Сезон:* {season['name']}
*Период:* {start_date} - {end_date}

*Главная цель:*
{season['goal']}

*Сезонные миссии:*
"""
    
    for i, mission in enumerate(season.get('missions', []), 1):
        response += f"{i}. {mission}\n"
    
    if season.get('habits'):
        response += f"\n*Привычки для трекинга:*\n"
        for habit in season['habits']:
            response += f"• {habit}\n"
    
    response += f"\n*Фокус месяца:* {', '.join(month.get('focus_categories', []))}"
    response += f"\n*Учебный план:* {curriculum.get('subject', 'Не задан')}"
    
    if month.get('rituals'):
        response += f"\n*Новые ритуалы:*\n"
        for ritual in month['rituals']:
            response += f"• {ritual}\n"
    
    response += "\n\n✅ *Система готова к работе!*"
    
    # Главное меню
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    markup.add(
        types.KeyboardButton("📅 Сегодня"),
        types.KeyboardButton("📊 Неделя"),
        types.KeyboardButton("📈 Месяц"),
        types.KeyboardButton("🌱 Мой сезон"),
        types.KeyboardButton("📚 Curriculum"),
        types.KeyboardButton("➕ Задача"),
        types.KeyboardButton("⚙️ Настройки")
    )
    
    bot.send_message(user_id, response, parse_mode="Markdown", reply_markup=markup)

@bot.message_handler(func=lambda message: message.text == "📅 Сегодня")
def today_tasks(message):
    user_id = message.chat.id
    storage = get_storage(user_id)
    
    today = datetime.now().strftime("%d.%m.%Y")
    tasks = storage.get_tasks_for_date(today)
    
    if tasks:
        response = f"📅 *Задачи на {today}:*\n\n"
        for i, task in enumerate(tasks, 1):
            status = "✅" if task.get('completed') else "⏳"
            category = task.get('category', '')
            category_emoji = {'🧠 Развитие': '🧠', '💪 Польза': '💪', '📚 Чтение': '📚', 
                            '🎨 Креатив': '🎨', '✅ Комфорт': '✅', '👥 Отношения': '👥'}.get(category, '')
            response += f"{i}. {status} {category_emoji} {task['title']}\n"
    else:
        response = f"🎉 На {today} задач нет!\n\nДобавь задачу через '➕ Задача'"
    
    bot.send_message(user_id, response, parse_mode="Markdown")

@bot.message_handler(func=lambda message: message.text == "➕ Задача")
def add_task_start(message):
    user_id = message.chat.id
    
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    categories = [
        "🧠 Развитие", 
        "💪 Польза", 
        "📚 Чтение", 
        "🎨 Креатив",
        "✅ Комфорт", 
        "👥 Отношения"
    ]
    for cat in categories:
        markup.add(types.KeyboardButton(cat))
    
    bot.send_message(
        user_id,
        "📝 *Добавление задачи*\n\n"
        "Выбери категорию задачи:",
        parse_mode="Markdown",
        reply_markup=markup
    )
    
    bot.register_next_step_handler(message, add_task_category)

def add_task_category(message):
    user_id = message.chat.id
    storage = get_storage(user_id)
    
    storage.data['temp_task'] = {'category': message.text}
    storage.save()
    
    markup = types.ReplyKeyboardRemove()
    bot.send_message(
        user_id,
        f"Категория: {message.text}\n\n"
        "Теперь напиши название задачи:",
        parse_mode="Markdown",
        reply_markup=markup
    )
    bot.register_next_step_handler(message, add_task_title)

def add_task_title(message):
    user_id = message.chat.id
    storage = get_storage(user_id)
    
    if 'temp_task' not in storage.data:
        storage.data['temp_task'] = {}
    
    storage.data['temp_task']['title'] = message.text
    storage.save()
    
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(
        types.KeyboardButton("Сегодня"),
        types.KeyboardButton("Завтра"),
        types.KeyboardButton("Через 3 дня"),
        types.KeyboardButton("Понедельник")
    )
    
    bot.send_message(
        user_id,
        f"Задача: {message.text}\n\n"
        "Выбери или напиши срок выполнения:",
        parse_mode="Markdown",
        reply_markup=markup
    )
    bot.register_next_step_handler(message, add_task_date)

def add_task_date(message):
    user_id = message.chat.id
    storage = get_storage(user_id)
    
    if 'temp_task' not in storage.data:
        bot.send_message(user_id, "❌ Ошибка. Начни заново.")
        return
    
    date_str = message.text.lower()
    today = datetime.now()
    
    try:
        if date_str == 'сегодня':
            due_date = today
        elif date_str == 'завтра':
            due_date = today + timedelta(days=1)
        elif date_str == 'через 3 дня':
            due_date = today + timedelta(days=3)
        elif date_str in ['понедельник', 'вторник', 'среда', 'четверг', 'пятница', 'суббота', 'воскресенье']:
            days_ahead = ['понедельник', 'вторник', 'среда', 'четверг', 'пятница', 'суббота', 'воскресенье']
            target_day = days_ahead.index(date_str)
            current_day = today.weekday()
            days_delta = (target_day - current_day) % 7
            if days_delta == 0:
                days_delta = 7
            due_date = today + timedelta(days=days_delta)
        else:
            due_date = datetime.strptime(date_str, "%d.%m.%Y")
        
        # Сохраняем задачу
        task = {
            'title': storage.data['temp_task']['title'],
            'category': storage.data['temp_task']['category'],
            'date': due_date.strftime("%d.%m.%Y"),
            'due_date': due_date.isoformat(),
            'created': datetime.now().isoformat(),
            'completed': False
        }
        
        storage.add_task(task)
        
        # Очищаем временные данные
        del storage.data['temp_task']
        storage.save()
        
        # Главное меню
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
        markup.add(
            types.KeyboardButton("📅 Сегодня"),
            types.KeyboardButton("📊 Неделя"),
            types.KeyboardButton("📈 Месяц"),
            types.KeyboardButton("🌱 Мой сезон"),
            types.KeyboardButton("📚 Curriculum"),
            types.KeyboardButton("➕ Задача"),
            types.KeyboardButton("⚙️ Настройки")
        )
        
        bot.send_message(
            user_id,
            f"✅ *Задача добавлена!*\n\n"
            f"📌 *{task['title']}*\n"
            f"🏷️ Категория: {task['category']}\n"
            f"📅 Срок: {task['date']}",
            parse_mode="Markdown",
            reply_markup=markup
        )
        
    except Exception as e:
        print(f"❌ Ошибка добавления задачи: {e}")
        bot.send_message(
            user_id,
            "❌ Ошибка. Используй формат ДД.ММ.ГГГГ",
            reply_markup=types.ReplyKeyboardRemove()
        )

@bot.message_handler(func=lambda message: message.text == "📊 Неделя")
def week_plan(message):
    user_id = message.chat.id
    storage = get_storage(user_id)
    
    today = datetime.now()
    week_start = today - timedelta(days=today.weekday())
    
    # Получаем фокус месяца
    focus_categories = storage.data['month'].get('focus_categories', ['🧠 Развитие', '💪 Польза'])
    
    # Генерируем план на неделю на основе фокуса
    days = ['Понедельник', 'Вторник', 'Среда', 'Четверг', 'Пятница', 'Суббота', 'Воскресенье']
    focus_by_day = []
    
    # Распределяем фокусы по дням
    for i in range(7):
        if i < len(focus_categories):
            focus_by_day.append(focus_categories[i])
        else:
            focus_by_day.append(focus_categories[i % len(focus_categories)])
    
    response = f"""📊 *План на неделю*
{week_start.strftime('%d.%m')} - {(week_start + timedelta(days=6)).strftime('%d.%m.%Y')}

"""
    
    for i, (day, focus) in enumerate(zip(days, focus_by_day)):
        date = (week_start + timedelta(days=i)).strftime('%d.%m')
        
        # Генерируем задачи для дня на основе фокуса
        focus_tasks = {
            '🧠 Развитие': ['Курс/учеба 1 час', 'Чтение 30 мин'],
            '💪 Польза': ['Уборка/организация', 'Спорт 30 мин'],
            '📚 Чтение': ['Чтение 50 страниц', 'Конспект'],
            '🎨 Креатив': ['Творчество 30 мин', 'Запись идей'],
            '✅ Комфорт': ['Уход за собой', 'Отдых от гаджетов'],
            '👥 Отношения': ['Общение с близкими', 'Встреча с друзьями'],
            '💰 Финансы': ['Учет финансов', 'Планирование бюджета'],
            '🏃 Здоровье': ['Зарядка 15 мин', 'Полезная еда']
        }
        
        tasks = focus_tasks.get(focus, ['Задачи по фокусу'])
        
        response += f"*{day} ({date}):* {focus}\n"
        for task in tasks:
            response += f"• {task}\n"
        response += "\n"
    
    # Награда за неделю
    response += "*🏆 Награда за неделю:* "
    rewards = ['Поход в кино', 'Вкусный ужин', 'Новая книга', 'День отдыха', 'Массаж']
    import random
    response += random.choice(rewards) + "\n\n"
    
    # Прогресс
    tasks_this_week = []
    for i in range(7):
        date_str = (week_start + timedelta(days=i)).strftime("%d.%m.%Y")
        tasks_this_week.extend(storage.get_tasks_for_date(date_str))
    
    completed = sum(1 for t in tasks_this_week if t.get('completed'))
    total = len(tasks_this_week)
    
    if total > 0:
        response += f"*Прогресс за неделю:* {completed}/{total} задач\n"
        progress_bar = "▓" * (completed * 10 // total) + "░" * (10 - (completed * 10 // total))
        response += f"`{progress_bar}` {completed*100//total}%\n"
    
    bot.send_message(user_id, response, parse_mode="Markdown")

@bot.message_handler(func=lambda message: message.text == "📈 Месяц")
def month_overview(message):
    user_id = message.chat.id
    storage = get_storage(user_id)
    
    today = datetime.now()
    month_name = today.strftime("%B %Y")
    
    season = storage.data['season']
    month_data = storage.data['month']
    curriculum = storage.data['curriculum']
    
    # Рассчитываем прогресс месяца
    month_start = datetime(today.year, today.month, 1)
    if today.month == 12:
        month_end = datetime(today.year + 1, 1, 1) - timedelta(days=1)
    else:
        month_end = datetime(today.year, today.month + 1, 1) - timedelta(days=1)
    
    days_passed = (today - month_start).days + 1
    days_total = (month_end - month_start).days + 1
    progress_percent = min(100, days_passed * 100 // days_total)
    
    response = f"""📈 *Обзор {month_name}*

*Прогресс месяца:* {days_passed}/{days_total} дней ({progress_percent}%)
`{"▓" * (progress_percent // 10)}{"░" * (10 - progress_percent // 10)}`

"""
    
    if month_data.get('theme'):
        response += f"*Тема месяца:* {month_data['theme']}\n\n"
    
    if month_data.get('focus_categories'):
        response += "*Фокус на ощущениях:*\n"
        categories = month_data['focus_categories']
        total_cats = len(categories)
        
        # Распределяем проценты для наглядности
        base_percent = 100 // total_cats
        remainder = 100 % total_cats
        
        for i, category in enumerate(categories):
            percent = base_percent + (1 if i < remainder else 0)
            response += f"{category} - {percent}%\n"
        response += "\n"
    
    if curriculum.get('subject'):
        response += f"*Учебный план:* {curriculum['subject']}\n"
        
        if curriculum.get('weekly_plan'):
            for i, week_plan in enumerate(curriculum['weekly_plan'][:4], 1):
                status = "✓" if i < curriculum.get('current_week', 1) else "→" if i == curriculum.get('current_week', 1) else ""
                response += f"• Неделя {i}: {week_plan[:30]}... {status}\n"
        else:
            # Автогенерация плана
            weeks = ['Основы синтаксиса', 'Структуры данных', 'Функции и модули', 'Проект']
            current_week = min(4, (days_passed - 1) // 7 + 1)
            
            for i, week in enumerate(weeks, 1):
                status = "✓" if i < current_week else "→" if i == current_week else ""
                response += f"• Неделя {i}: {week} {status}\n"
        response += "\n"
    
    if month_data.get('rituals'):
        response += "*Ритуалы месяца:*\n"
        for ritual in month_data['rituals']:
            response += f"• {ritual}\n"
        response += "\n"
    
    if month_data.get('reading_list'):
        response += "*Reading List:*\n"
        for i, book in enumerate(month_data['reading_list'][:3], 1):
            status = "✓" if i == 1 else "→" if i == 2 else ""
            response += f"{i}. {book} {status}\n"
        response += "\n"
    
    # Статистика
    month_tasks = []
    for task in storage.data.get('tasks', []):
        try:
            task_date = datetime.fromisoformat(task.get('due_date', ''))
            if month_start <= task_date <= month_end:
                month_tasks.append(task)
        except:
            pass
    
    completed = sum(1 for t in month_tasks if t.get('completed'))
    total = len(month_tasks)
    
    if total > 0:
        response += f"*Статистика за месяц:*\n"
        response += f"✅ Задач выполнено: {completed}/{total} ({completed*100//total if total > 0 else 0}%)\n"
    
    bot.send_message(user_id, response, parse_mode="Markdown")

@bot.message_handler(func=lambda message: message.text == "🌱 Мой сезон")
def season_progress(message):
    user_id = message.chat.id
    storage = get_storage(user_id)
    
    season = storage.data['season']
    
    if not season.get('is_setup'):
        bot.send_message(user_id, "❌ Сезон не настроен. Используй /setup")
        return
    
    start_date = datetime.fromisoformat(season['start_date'])
    end_date = datetime.fromisoformat(season['end_date'])
    today = datetime.now()
    
    days_passed = (today - start_date).days + 1
    days_total = (end_date - start_date).days + 1
    progress_percent = min(100, max(0, days_passed * 100 // days_total))
    
    response = f"""🌱 *Мой сезон: {season['name']}*

*Прогресс:* {days_passed}/{days_total} дней ({progress_percent}%)
`{"▓" * (progress_percent // 10)}{"░" * (10 - progress_percent // 10)}`

*Период:* {start_date.strftime('%d.%m.%Y')} - {end_date.strftime('%d.%m.%Y')}
*До конца сезона:* {max(0, days_total - days_passed)} дней

"""
    
    if season.get('goal'):
        response += f"*Главная цель:*\n{season['goal']}\n\n"
    
    if season.get('missions'):
        response += "*Сезонные миссии:*\n"
        for i, mission in enumerate(season['missions'], 1):
            # Простая логика выполнения (каждая 4я миссия выполнена)
            status = "✅" if i % 4 == 0 else "🔄" if i % 4 == 1 else "⏳"
            response += f"{status} {mission}\n"
        response += "\n"
    
    if season.get('habits'):
        response += "*Привычки для трекинга:*\n"
        for habit in season['habits']:
            # Случайный стрик для демонстрации
            import random
            streak = random.randint(5, 30)
            fire = "🔥" * min(5, streak // 7)
            response += f"• {habit} {fire} {streak} дней\n"
        response += "\n"
    
    # Подсчитываем статистику
    season_tasks = []
    for task in storage.data.get('tasks', []):
        try:
            task_date = datetime.fromisoformat(task.get('due_date', ''))
            if start_date <= task_date <= end_date:
                season_tasks.append(task)
        except:
            pass
    
    completed = sum(1 for t in season_tasks if t.get('completed'))
    total = len(season_tasks)
    
    if total > 0:
        response += f"*Статистика за сезон:*\n"
        response += f"✅ Задач выполнено: {completed}/{total}\n"
        response += f"📈 Продуктивность: {completed*100//total if total > 0 else 0}%\n\n"
    
    # Достижения
    achievements = []
    if completed >= 10:
        achievements.append("🏆 Мастер продуктивности")
    if days_passed >= 30:
        achievements.append("🏆 Месяц дисциплины")
    if len(season.get('missions', [])) >= 3:
        achievements.append("🏆 Стратег")
    
    if achievements:
        response += "*Достижения:*\n"
        for achievement in achievements:
            response += f"• {achievement}\n"
    
    bot.send_message(user_id, response, parse_mode="Markdown")

@bot.message_handler(func=lambda message: message.text == "📚 Curriculum")
def curriculum_view(message):
    user_id = message.chat.id
    storage = get_storage(user_id)
    
    curriculum_data = storage.data['curriculum']
    
    if not curriculum_data.get('subject'):
        bot.send_message(
            user_id,
            "📚 *Учебный план не настроен*\n\n"
            "Настрой учебный план через /setup\n"
            "или прямо сейчас напиши, что хочешь изучить:",
            parse_mode="Markdown"
        )
        bot.register_next_step_handler(message, quick_curriculum_setup)
        return
    
    subject = curriculum_data.get('subject', 'Не задан')
    description = curriculum_data.get('description', '')
    current_week = curriculum_data.get('current_week', 1)
    
    response = f"""📚 *Учебный план (Curriculum)*

*Предмет:* {subject}

"""
    
    if description:
        response += f"*Описание:*\n{description}\n\n"
    
    # План по неделям
    weeks_plan = curriculum_data.get('weekly_plan', [])
    if not weeks_plan:
        # Автогенерация плана
        weeks_plan = [
            "Основы и введение в тему",
            "Изучение ключевых концепций", 
            "Практика и применение",
            "Проект и закрепление"
        ]
    
    response += "*План по неделям:*\n"
    for i, week_plan in enumerate(weeks_plan[:4], 1):
        if i < current_week:
            status = "✅"
        elif i == current_week:
            status = "→"
        else:
            status = "⏳"
        
        response += f"*Неделя {i}:* {status}\n"
        response += f"{week_plan}\n\n"
    
    # Ресурсы
    response += "*Рекомендуемые ресурсы:*\n"
    resources = [
        "• Курсы на Stepik/Coursera",
        "• Книги по теме",
        "• Практические задания",
        "• Сообщество/форумы"
    ]
    for resource in resources:
        response += f"{resource}\n"
    
    # Рекомендации
    response += "\n*Рекомендации по изучению:*\n"
    recommendations = [
        "1. Выделяй 1-2 часа ежедневно",
        "2. Делай конспекты ключевых идей", 
        "3. Практикуйся сразу после теории",
        "4. Дели прогресс с другими"
    ]
    for rec in recommendations:
        response += f"{rec}\n"
    
    # Кнопки управления
    markup = types.InlineKeyboardMarkup()
    markup.row(
        types.InlineKeyboardButton("📝 Изменить план", callback_data="edit_curriculum"),
        types.InlineKeyboardButton("✅ Отметить неделю", callback_data="complete_week")
    )
    markup.row(
        types.InlineKeyboardButton("➕ Добавить ресурс", callback_data="add_resource"),
        types.InlineKeyboardButton("📊 Прогресс", callback_data="curriculum_progress")
    )
    
    bot.send_message(user_id, response, parse_mode="Markdown", reply_markup=markup)

def quick_curriculum_setup(message):
    user_id = message.chat.id
    storage = get_storage(user_id)
    
    storage.update_curriculum(subject=message.text)
    
    bot.send_message(
        user_id,
        f"✅ *Учебный план создан: {message.text}*\n\n"
        "Теперь ты можешь:\n"
        "• Смотреть детальный план через '📚 Curriculum'\n"
        "• Настроить его через кнопки в плане\n"
        "• Добавить описание и ресурсы",
        parse_mode="Markdown"
    )

@bot.message_handler(func=lambda message: message.text == "⚙️ Настройки")
def settings_menu(message):
    user_id = message.chat.id
    storage = get_storage(user_id)
    
    settings = storage.data['settings']
    season = storage.data['season']
    
    response = """⚙️ *Настройки системы*

*Основные настройки:*
"""
    
    response += f"🌍 Часовой пояс: {settings['timezone']}\n"
    response += f"🔔 Уведомления: {'Включены' if settings['enable_notifications'] else 'Выключены'}\n"
    if settings['enable_notifications']:
        response += f"   Время: {settings['notification_time']}\n"
    
    response += f"\n*Текущий сезон:* {season['name']}\n"
    if season.get('is_setup'):
        start_date = datetime.fromisoformat(season['start_date']).strftime('%d.%m.%Y')
        response += f"   Начало: {start_date}\n"
        response += f"   Цель: {season.get('goal', 'Не задана')[:50]}...\n"
    
    # Кнопки настроек
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("🌍 Изменить часовой пояс", callback_data="set_timezone"),
        types.InlineKeyboardButton("🔔 Управление уведомлениями", callback_data="notifications"),
        types.InlineKeyboardButton("🔄 Сменить сезон", callback_data="change_season"),
        types.InlineKeyboardButton("📅 Изменить дату начала", callback_data="change_start_date"),
        types.InlineKeyboardButton("📊 Сбросить статистику", callback_data="reset_stats"),
        types.InlineKeyboardButton("📤 Экспорт данных", callback_data="export_data")
    )
    
    bot.send_message(user_id, response, parse_mode="Markdown", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):
    user_id = call.message.chat.id
    storage = get_storage(user_id)
    
    if call.data == "edit_curriculum":
        bot.send_message(
            user_id,
            "📝 *Редактирование учебного плана*\n\n"
            "Напиши новый предмет или план:"
        )
        bot.register_next_step_handler(call.message, process_curriculum_edit)
    
    elif call.data == "complete_week":
        curriculum = storage.data['curriculum']
        current_week = curriculum.get('current_week', 1)
        storage.update_curriculum(current_week=current_week + 1)
        
        bot.answer_callback_query(call.id, f"✅ Неделя {current_week} завершена!")
        bot.edit_message_text(
            f"🎉 Неделя {current_week} отмечена как завершенная!\n"
            f"Переходим к неделе {current_week + 1}",
            user_id,
            call.message.message_id
        )
    
    elif call.data == "change_season":
        markup = types.InlineKeyboardMarkup()
        seasons = [
            ("❄️ Зима", "winter"),
            ("🌱 Весна", "spring"),
            ("☀️ Лето", "summer"),
            ("🍂 Осень", "autumn")
        ]
        
        for emoji, season in seasons:
            markup.add(types.InlineKeyboardButton(f"{emoji} Начать {season}", callback_data=f"start_{season}"))
        
        bot.send_message(
            user_id,
            "🔄 *Смена сезона*\n\n"
            "Выбери новый сезон для начала:\n\n"
            "⚠️ *Внимание:* При смене сезона текущий прогресс сохранится, "
            "но начнется новый 90-дневный период.",
            parse_mode="Markdown",
            reply_markup=markup
        )
    
    elif call.data.startswith("start_"):
        season_type = call.data.split("_")[1]
        today = datetime.now()
        year = today.year
        
        season_names = {
            "winter": f"Зима {year}",
            "spring": f"Весна {year}",
            "summer": f"Лето {year}",
            "autumn": f"Осень {year}"
        }
        
        season_num = {"winter": 1, "spring": 2, "summer": 3, "autumn": 4}[season_type]
        
        storage.update_season(
            name=season_names[season_type],
            number=season_num,
            year=year,
            start_date=today.isoformat(),
            end_date=(today + timedelta(days=90)).isoformat(),
            goal="",
            missions=[],
            habits=[],
            is_setup=False
        )
        
        bot.send_message(
            user_id,
            f"✅ *Новый сезон начат: {season_names[season_type]}*\n\n"
            f"Период: {today.strftime('%d.%m.%Y')} - {(today + timedelta(days=90)).strftime('%d.%m.%Y')}\n\n"
            "Теперь настрой сезон через /setup",
            parse_mode="Markdown"
        )
    
    elif call.data == "change_start_date":
        bot.send_message(
            user_id,
            "📅 *Изменение даты начала сезона*\n\n"
            "Введи новую дату начала сезона в формате ДД.ММ.ГГГГ:\n\n"
            "Пример: 01.01.2024",
            parse_mode="Markdown"
        )
        bot.register_next_step_handler(call.message, process_new_start_date)
    
    elif call.data == "set_timezone":
        markup = types.InlineKeyboardMarkup(row_width=2)
        timezones = [
            ("Москва", "Europe/Moscow"),
            ("Екатеринбург", "Asia/Yekaterinburg"),
            ("Новосибирск", "Asia/Novosibirsk"),
            ("Владивосток", "Asia/Vladivostok"),
            ("Калининград", "Europe/Kaliningrad")
        ]
        
        for name, tz in timezones:
            markup.add(types.InlineKeyboardButton(name, callback_data=f"tz_{tz}"))
        
        bot.send_message(
            user_id,
            "🌍 *Выбор часового пояса*\n\n"
            "Выбери свой часовой пояс:",
            parse_mode="Markdown",
            reply_markup=markup
        )
    
    elif call.data.startswith("tz_"):
        timezone = call.data[3:]
        storage.data['settings']['timezone'] = timezone
        storage.save()
        
        bot.send_message(user_id, f"✅ Часовой пояс изменен на: {timezone}")

def process_curriculum_edit(message):
    user_id = message.chat.id
    storage = get_storage(user_id)
    
    storage.update_curriculum(subject=message.text)
    
    bot.send_message(user_id, "✅ Учебный план обновлен!")

def process_new_start_date(message):
    user_id = message.chat.id
    storage = get_storage(user_id)
    
    try:
        new_start = datetime.strptime(message.text, "%d.%m.%Y")
        new_end = new_start + timedelta(days=90)
        
        storage.update_season(
            start_date=new_start.isoformat(),
            end_date=new_end.isoformat()
        )
        
        bot.send_message(
            user_id,
            f"✅ *Дата начала сезона изменена!*\n\n"
            f"Новый период: {new_start.strftime('%d.%m.%Y')} - {new_end.strftime('%d.%m.%Y')}",
            parse_mode="Markdown"
        )
    except:
        bot.send_message(user_id, "❌ Неверный формат даты. Используй ДД.ММ.ГГГГ")

@bot.message_handler(commands=['help', 'помощь'])
def help_command(message):
    help_text = """📚 *Помощь по системе NO-BRAINROT*

*Основные команды:*
/start - Запустить бота
/setup - Настроить систему
/help - Эта справка

*Главное меню:*
• *🎯 Начать настройку* - Первичная настройка системы
• *📅 Сегодня* - Задачи на сегодня
• *📊 Неделя* - План на неделю с фокусом
• *📈 Месяц* - Обзор месяца и прогресс
• *🌱 Мой сезон* - Прогресс по 90-дневному сезону
• *📚 Curriculum* - Учебный план и управление им
• *➕ Задача* - Добавить новую задачу
• *⚙️ Настройки* - Настройки системы

*Система NO-BRAINROT:*
1. 🌱 4 сезона по 90 дней в году
2. 🎯 Ставим главную цель на сезон
3. 📋 Определяем сезонные миссии
4. 🎭 Выбираем фокус на ощущениях
5. 📚 Создаем учебные планы (Curriculum)
6. 🔄 Внедряем новые ритуалы вместо скроллинга
7. 🏆 Награждаем себя каждую неделю

*Как начать:*
1. Нажми "🎯 Начать настройку"
2. Пройди 6 шагов настройки
3. Добавляй задачи через "➕ Задача"
4. Следи за прогрессом через "🌱 Мой сезон"

*Советы:*
• Начинай с небольших целей
• Фокусируйся на 2-3 категориях в месяц
• Вознаграждай себя за маленькие победы
• Используй учебные планы для структурированного обучения"""
    
    bot.send_message(message.chat.id, help_text, parse_mode="Markdown")

print("🤖 FocusYearBot запускается...")
print("=" * 60)
print("Система NO-BRAINROT готова к работе!")
print("=" * 60)
bot.infinity_polling()
if __name__ == "__main__":
    print("🤖 FocusYearBot запускается на Render...")
    print(f"Токен: {'установлен' if TOKEN else 'НЕ НАЙДЕН'}")
    print("=" * 60)
    bot.infinity_polling()
# Оставьте пустым или добавьте:
print("Этот файл не должен запускаться напрямую")