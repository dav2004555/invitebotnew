# bot_api/handlers/status.py
from aiogram import types
from db.database import SessionLocal
from db.models import Invite
from scheduler.scheduler import scheduler_running, userbot_manager
from config import INVITES_LIMIT_PER_DAY
from aiogram.filters import Command

def register_handlers(dp):
    async def status_handler(message: types.Message):
        """Показывает статус приглашений из базы"""
        db = SessionLocal()
        invites = db.query(Invite).all()
        
        if not invites:
            text = "В базе нет пользователей для приглашения."
        else:
            text = "📋 Статус приглашений:\n"
            for inv in invites:
                text += f"- {inv.username}: {inv.status}\n"
        
        # Статус планировщика
        text += f"\n⏱ Планировщик работает: {'Да' if scheduler_running else 'Нет'}\n\n"

        # Лимиты аккаунтов
        text += "💻 Аккаунты:\n"
        for acc in userbot_manager.accounts:
            text += f"- {acc['client'].session.filename}: {acc['invites_today']}/{INVITES_LIMIT_PER_DAY} приглашений сегодня\n"
        
        await message.reply(text)

    dp.message.register(status_handler, Command(commands=["status"]))