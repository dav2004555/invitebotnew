import asyncio
from telethon import TelegramClient
from userbots.bot_manager import UserBotManager
from config import API_ID, API_HASH

# Сессии юзерботов
session_files = [
    "userbots/accounts/user1.session",
    "userbots/accounts/user2.session",
    "userbots/accounts/user3.session"
]

accounts = []
for session in session_files:
    client = TelegramClient(session, API_ID, API_HASH)
    accounts.append({
        "client": client,
        "invites_today": 0,
        "last_used": None
    })

manager = UserBotManager(accounts)

# В памяти храним ссылку на группу от пользователя
user_group_links = {}

async def start_for_user(user_id: int):
    if user_id not in user_group_links:
        # Если нет ссылки — ничего не делаем, спрашиваем пользователя через бота
        print("⚠️ Нужно прислать ссылку на группу через бот")
        return

    group_link = user_group_links[user_id]
    await manager.start_all()  # подключаем все юзерботы
    await manager.invite_users(group_link)
    print(f"✅ Юзерботы начали приглашать пользователей в {group_link}")

# Пример вызова (будет использоваться после получения ссылки от пользователя)
# user_group_links[123456] = "https://t.me/имя_группы"
# asyncio.run(start_for_user(123456))