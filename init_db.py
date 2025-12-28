import asyncio
import sys
import os

# Добавляем текущую директорию в путь
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

async def main():
    try:
        # Импортируем здесь, чтобы избежать ошибок
        from bot.database.db_session import init_db
        print("🔄 Инициализация базы данных...")
        await init_db()
        print("✅ База данных успешно создана!")
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())