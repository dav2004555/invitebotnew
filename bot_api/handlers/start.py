from aiogram import types
from aiogram.filters import Command
from userbots.bot_manager import userbot_manager
from scheduler.scheduler import start_invites
from telethon.errors import ChatAdminRequiredError

user_group_links = {}

def register_handlers(dp):
    # Команда /start
    async def start_handler(message: types.Message):
        text = (
            "Привет! 👋\n\n"
            "Я помогу тебе приглашать пользователей в твою группу.\n"
            "Сначала пришли мне ссылку на твою группу.\n\n"
            "Команды:\n"
            "/addlist - добавить список пользователей для приглашения\n"
            "/status - проверить статус кампании\n"
            "/start_scheduler - запустить планировщик приглашений (бот должен быть админом)"
        )
        await message.answer(text)

    # Команда /start_scheduler
    async def start_scheduler_command(message: types.Message):
        user_id = message.from_user.id
        if user_id not in user_group_links:
            await message.reply(
                "⚠️ Пожалуйста, пришли мне ссылку на твою группу "
                "(например, https://t.me/имя_группы), где я должен работать."
            )
            return

        group_link = user_group_links[user_id]

        try:
            await userbot_manager.ensure_bot_is_admin(group_link)
            await userbot_manager.start_all()
            await userbot_manager.promote_userbots_to_admin(group_link)
            start_invites(group_link)
            await message.reply("✅ Планировщик приглашений включён, юзерботы запущены.")
        except ChatAdminRequiredError:
            await message.reply(
                "⚠️ Мне нужны права администратора в этой группе!\n"
                "Добавь меня в группу и дай права админа."
            )
        except Exception as e:
            await message.reply(f"❌ Произошла ошибка: {e}")

    # Сообщения с ссылкой на группу
    async def receive_group_link(message: types.Message):
        user_id = message.from_user.id
        user_group_links[user_id] = message.text.strip()
        await message.reply(
            "✅ Ссылка сохранена! Теперь можешь запустить планировщик /start_scheduler"
        )

    # Регистрируем хэндлеры через фильтры aiogram 3.x
    dp.message.register(start_handler, Command(commands=["start"]))
    dp.message.register(start_scheduler_command, Command(commands=["start_scheduler"]))
    dp.message.register(receive_group_link, lambda message: message.text.startswith("https://t.me/"))