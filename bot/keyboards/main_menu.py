from telebot import types

def get_main_keyboard():
    """Главное меню"""
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    
    markup.add(
        types.KeyboardButton("📅 Сегодня"),
        types.KeyboardButton("📊 Неделя"),
        types.KeyboardButton("📈 Месяц")
    )
    
    markup.add(
        types.KeyboardButton("🌱 Мой сезон"),
        types.KeyboardButton("📚 Curriculum")
    )
    
    markup.add(
        types.KeyboardButton("➕ Задача"),
        types.KeyboardButton("⚙️ Настройки")
    )
    
    return markup

def get_categories_keyboard():
    """Клавиатура категорий-ощущений"""
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    
    categories = [
        "✅ Комфорт",
        "🧠 Развитие", 
        "🎨 Творчество",
        "📚 Чтение",
        "💪 Польза",
        "🏃 Здоровье",
        "💰 Финансы",
        "👥 Отношения"
    ]
    
    for category in categories:
        markup.add(types.KeyboardButton(category))
    
    return markup

def get_priority_keyboard():
    """Клавиатура приоритетов"""
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    
    markup.row(
        types.KeyboardButton("🔴 Высокий"),
        types.KeyboardButton("🟡 Средний"),
        types.KeyboardButton("🟢 Низкий")
    )
    
    return markup

def get_yes_no_keyboard():
    """Клавиатура Да/Нет"""
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    
    markup.row(
        types.KeyboardButton("✅ Да"),
        types.KeyboardButton("❌ Нет")
    )
    
    return markup