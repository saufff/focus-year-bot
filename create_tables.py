import asyncio
from bot.database.db_session import async_session, init_db

async def main():
    await init_db()
    print("✅ База данных инициализирована!")

if __name__ == "__main__":
    asyncio.run(main())