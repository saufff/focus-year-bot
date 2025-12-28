import telebot
from telebot import types
from bot.database.db_session import get_session
from bot.database.models import User
from bot.keyboards.main_menu import get_main_keyboard
from datetime import datetime

def register_start_handlers(bot):
    
    @bot.message_handler(commands=['start'])
    def cmd_start(message):
        session = get_session()
        try:
            # Проверяем наличие пользователя
            user = session.query(User).filter_by(telegram_id=message.chat.id).first()
            
            if not user:
                # Создаем нового пользователя
                user = User(
                    telegram_id=message.chat.id,
                    username=message.chat.username,
                    first_name=message.chat.first_name,
                    last_name=message.chat.last_name
                )
                session.add(user)
                session.commit()
                print(f"✅ Новый пользователь: {user.telegram_id}")
            
            # Отправляем приветственное сообщение
            welcome_text = """🎯 *Добро пожаловать в FocusYearBot!*
            
Я помогу тебе организовать год по системе NO-BRAINROT:

🌱 *4 сезона по 90 дней*
• Ставь сезонные миссии
• Определяй главную цель

🎭 *Фокус на ощущениях*
• Выбирай категории для фокуса
• Планируй месяцы по настроению

📚 *Учебные планы (Curriculum)*
• Создавай персональные курсы
• Изучай то, что интересно

🔄 *Новые ритуалы*
• Заменяй скроллинг на развитие
• Создавай полезные привычки

🏆 *Еженедельные награды*
• Награждай себя за прогресс
• Закрепляй новые нейронные связи

*Используй кнопки меню ниже 👇*"""
            
            bot.send_message(
                message.chat.id,
                welcome_text,
                parse_mode="Markdown",
                reply_markup=get_main_keyboard()
            )
            
        except Exception as e:
            print(f"❌ Ошибка в /start: {e}")
            bot.send_message(message.chat.id, "❌ Произошла ошибка. Попробуйте позже.")
        finally:
            session.close()
    
    @bot.message_handler(commands=['setup'])
    def cmd_setup(message):
        session = get_session()
        try:
            user = session.query(User).filter_by(telegram_id=message.chat.id).first()
            if not user:
                bot.send_message(message.chat.id, "Сначала используйте /start")
                return
            
            # Определяем текущий сезон
            today = datetime.now()
            if today.month in [12, 1, 2]:
                season_name = f"Зима {today.year}"
                season_num = 1
            elif today.month in [3, 4, 5]:
                season_name = f"Весна {today.year}"
                season_num = 2
            elif today.month in [6, 7, 8]:
                season_name = f"Лето {today.year}"
                season_num = 3
            else:
                season_name = f"Осень {today.year}"
                season_num = 4
            
            setup_text = f"""🔧 *Настройка системы NO-BRAINROT*

*Текущий сезон:* {season_name}
*Период:* 90 дней

*Шаг 1/4: Главная цель сезона*
Чего ты хочешь достичь за эти 90 дней?

*Примеры:*
• Стать дисциплинированнее
• Погрузиться в тему здоровья
• Освоить новое хобби
• Улучшить навыки в работе

*Напиши свою цель одной фразой:*"""
            
            bot.send_message(
                message.chat.id,
                setup_text,
                parse_mode="Markdown"
            )
            
            # Сохраняем данные сезона для следующего шага
            bot.user_data = bot.user_data or {}
            bot.user_data[message.chat.id] = {
                'setup_step': 1,
                'season_data': {
                    'name': season_name,
                    'number': season_num,
                    'year': today.year,
                    'user_id': user.id
                }
            }
            
            # Регистрируем следующий шаг
            bot.register_next_step_handler(message, process_season_goal)
            
        except Exception as e:
            print(f"❌ Ошибка в /setup: {e}")
            bot.send_message(message.chat.id, "❌ Произошла ошибка.")
        finally:
            session.close()
    
    def process_season_goal(message):
        chat_id = message.chat.id
        user_data = bot.user_data.get(chat_id, {})
        
        if user_data.get('setup_step') != 1:
            bot.send_message(chat_id, "❌ Начните настройку с /setup")
            return
        
        # Сохраняем цель
        user_data['season_data']['goal'] = message.text
        user_data['setup_step'] = 2
        bot.user_data[chat_id] = user_data
        
        bot.send_message(
            chat_id,
            f"🎯 *Цель принята: {message.text}*\n\n"
            "*Шаг 2/4: Сезонные миссии*\n"
            "Что конкретно ты сделаешь для этой цели?\n"
            "Напиши 3-5 пунктов (каждый с новой строки):\n\n"
            "*Пример:*\n"
            "1. Читать 30 минут в день\n"
            "2. Медитировать 10 минут утром\n"
            "3. Проходить 1 урок курса ежедневно\n"
            "4. Писать отчет о прогрессе каждую неделю",
            parse_mode="Markdown"
        )
        
        bot.register_next_step_handler(message, process_season_missions)
    
    def process_season_missions(message):
        chat_id = message.chat.id
        user_data = bot.user_data.get(chat_id, {})
        
        if user_data.get('setup_step') != 2:
            bot.send_message(chat_id, "❌ Начните настройку с /setup")
            return
        
        # Сохраняем миссии
        missions = [m.strip() for m in message.text.split('\n') if m.strip()]
        user_data['season_data']['missions'] = missions
        user_data['setup_step'] = 3
        bot.user_data[chat_id] = user_data
        
        bot.send_message(
            chat_id,
            "✅ *Миссии записаны!*\n\n"
            "*Шаг 3/4: Привычки для трекинга*\n"
            "Какие ежедневные/еженедельные привычки будешь отслеживать?\n\n"
            "*Пример:*\n"
            "• Ежедневная медитация\n"
            "• Еженедельный спорт\n"
            "• Ежедневное чтение\n\n"
            "Напиши 2-3 привычки:",
            parse_mode="Markdown"
        )
        
        bot.register_next_step_handler(message, process_habits)
    
    def process_habits(message):
        chat_id = message.chat.id
        user_data = bot.user_data.get(chat_id, {})
        
        if user_data.get('setup_step') != 3:
            bot.send_message(chat_id, "❌ Начните настройку с /setup")
            return
        
        # Сохраняем привычки
        habits = [h.strip() for h in message.text.split('\n') if h.strip()]
        user_data['season_data']['habits'] = habits
        user_data['setup_step'] = 4
        bot.user_data[chat_id] = user_data
        
        from bot.keyboards.main_menu import get_categories_keyboard
        
        bot.send_message(
            chat_id,
            "✅ *Привычки записаны!*\n\n"
            "*Шаг 4/4: Фокус первого месяца*\n"
            "На каких ощущениях сфокусируешься в этом месяце?\n\n"
            "Выбери 2-3 категории:",
            parse_mode="Markdown",
            reply_markup=get_categories_keyboard()
        )
        
        # Для этого шага нужна специальная обработка
        bot.register_next_step_handler(message, process_first_month_categories)
    
    def process_first_month_categories(message):
        chat_id = message.chat.id
        user_data = bot.user_data.get(chat_id, {})
        
        if user_data.get('setup_step') != 4:
            bot.send_message(chat_id, "❌ Начните настройку с /setup")
            return
        
        # Сохраняем категории
        user_data['first_month_categories'] = message.text
        bot.user_data[chat_id] = user_data
        
        # Завершаем настройку
        complete_setup(bot, chat_id, user_data)
    
    def complete_setup(bot, chat_id, user_data):
        session = get_session()
        try:
            season_data = user_data.get('season_data', {})
            
            # Создаем сезон в БД
            from bot.database.models import Season
            from datetime import datetime, timedelta
            
            # Рассчитываем даты сезона (90 дней)
            start_date = datetime.now()
            end_date = start_date + timedelta(days=90)
            
            season = Season(
                user_id=season_data.get('user_id'),
                name=season_data.get('name'),
                year=season_data.get('year'),
                season_number=season_data.get('number'),
                main_goal=season_data.get('goal'),
                seasonal_missions=season_data.get('missions', []),
                habits=season_data.get('habits', []),
                start_date=start_date,
                end_date=end_date,
                is_active=True
            )
            
            session.add(season)
            session.commit()
            
            # Формируем итоговое сообщение
            summary = f"""🎉 *Настройка системы NO-BRAINROT завершена!*

*Сезон:* {season.name}
*Период:* {start_date.strftime('%d.%m.%Y')} - {end_date.strftime('%d.%m.%Y')}

*Главная цель:*
{season.main_goal}

*Сезонные миссии:*
"""
            
            for i, mission in enumerate(season.seasonal_missions or [], 1):
                summary += f"{i}. {mission}\n"
            
            summary += f"\n*Привычки для трекинга:*\n"
            for habit in season.habits or []:
                summary += f"• {habit}\n"
            
            summary += f"\n*Фокус первого месяца:* {user_data.get('first_month_categories', 'Не выбрано')}\n\n"
            summary += "✅ *Система готова к работе!*\n\n"
            summary += "Используй кнопки меню:\n"
            summary += "• 📅 Сегодня - задачи на сегодня\n"
            summary += "• 📊 Неделя - план на неделю\n"
            summary += "• 📈 Месяц - обзор месяца\n"
            summary += "• 🌱 Мой сезон - прогресс по сезону\n"
            summary += "• 📚 Curriculum - учебный план\n"
            summary += "• ➕ Задача - добавить задачу"
            
            bot.send_message(
                chat_id,
                summary,
                parse_mode="Markdown",
                reply_markup=get_main_keyboard()
            )
            
            # Очищаем временные данные
            if chat_id in bot.user_data:
                del bot.user_data[chat_id]
            
        except Exception as e:
            print(f"❌ Ошибка завершения настройки: {e}")
            bot.send_message(chat_id, "❌ Ошибка при сохранении данных.")
        finally:
            session.close()
    
    @bot.message_handler(commands=['help'])
    def cmd_help(message):
        help_text = """📚 *Помощь по системе NO-BRAINROT*

*Основные команды:*
/start - Запустить бота
/setup - Настроить систему
/help - Эта справка

*Главное меню:*
• *📅 Сегодня* - Задачи на сегодня
• *📊 Неделя* - План на неделю
• *📈 Месяц* - Обзор месяца
• *🌱 Мой сезон* - Прогресс по сезону
• *📚 Curriculum* - Учебный план
• *➕ Задача* - Добавить задачу
• *⚙️ Настройки* - Настройки бота

*Система NO-BRAINROT:*
1. Делим год на 4 сезона по 90 дней
2. В начале сезона ставим главную цель
3. Определяем сезонные миссии
4. Выбираем фокус на ощущениях
5. Создаем учебные планы (Curriculum)
6. Внедряем новые ритуалы вместо скроллинга
7. Награждаем себя каждую неделю

*Цель:* Выйти из года новым человеком!"""
        
        bot.send_message(message.chat.id, help_text, parse_mode="Markdown")