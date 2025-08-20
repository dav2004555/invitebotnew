# stop.py
from aiogram import types
from aiogram.filters import Command

def register_handlers(dp):
    async def stop_scheduler_command(message: types.Message):
        await message.answer("⏹️ Планировщик остановлен.")
        # сюда добавь код для остановки планировщика

    dp.message.register(stop_scheduler_command, Command(commands=["stop_scheduler"]))