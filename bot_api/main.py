import asyncio
from aiogram import Bot, Dispatcher
from config import BOT_TOKEN
from bot_api.handlers import start, add_list, stop, status

# Создаём бота и диспетчер
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Регистрируем хэндлеры через функции register_handlers
start.register_handlers(dp)
add_list.register_handlers(dp)
stop.register_handlers(dp)
status.register_handlers(dp)

async def main():
    print("Бот запущен ✅")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())