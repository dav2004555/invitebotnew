from aiogram import types
from aiogram.filters import Command
from db.database import SessionLocal
from db.models import Invite, Campaign
from userbots.bot_manager import userbot_manager
from telethon.errors import ChatAdminRequiredError
import asyncio

def register_handlers(dp):
    async def add_list_handler(message: types.Message):
        try:
            args = message.text.split()[1:]  # пропускаем команду
            if not args:
                await message.answer(
                    "Пожалуйста, добавьте список username через пробел, например:\n"
                    "/addlist @user1 @user2 https://t.me/твоя_группа"
                )
                return

            # Последний аргумент предполагаем как ссылку на группу
            group_link = args[-1] if args[-1].startswith("https://t.me/") else None
            usernames = args[:-1] if group_link else args

            if not group_link:
                await message.answer(
                    "⚠️ Не указана ссылка на группу. Формат:\n"
                    "/addlist @user1 @user2 https://t.me/твоя_группа"
                )
                return

            db = SessionLocal()

            # Создаём новую кампанию для этой группы
            campaign = Campaign(group_id=1, name=f"Кампания {len(usernames)}")
            db.add(campaign)
            db.commit()
            db.refresh(campaign)

            # Добавляем пользователей в таблицу Invite
            for username in usernames:
                invite = Invite(campaign_id=campaign.id, username=username)
                db.add(invite)
            db.commit()
            await message.answer(f"✅ Добавлено {len(usernames)} пользователей в очередь на приглашение.")

            # Проверка: бот админ
            try:
                await userbot_manager.ensure_bot_is_admin(group_link)
            except ChatAdminRequiredError:
                await message.answer(
                    "⚠️ Бот должен быть админом в группе, чтобы юзерботы могли добавлять участников.\n"
                    "Пожалуйста, добавьте меня и дайте права администратора."
                )
                return

            # Запуск юзерботов для добавления участников
            await userbot_manager.start_all()
            await userbot_manager.promote_userbots_to_admin(group_link)
            await userbot_manager.invite_users(group_link)
            await message.answer("✅ Юзерботы начали добавлять пользователей в группу.")

        except Exception as e:
            await message.answer(f"❌ Ошибка: {e}")

    # Регистрируем команду
    dp.message.register(add_list_handler, Command(commands=["addlist"]))