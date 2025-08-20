import asyncio
from telethon import TelegramClient
import os

API_ID = 28111482 
API_HASH = 'bd8ee63c496ac8a31eb7f75c960110ce'

sessions_dir = os.path.join(os.path.dirname(__file__), "accounts")
sessions = ["user1.session", "user2.session", "user3.session"]

async def main():
    for session_name in sessions:
        session_path = os.path.join(sessions_dir, session_name)
        client = TelegramClient(session_path, API_ID, API_HASH)
        await client.start()
        me = await client.get_me()
        print(f"{session_name} подключен: {me.first_name} (@{me.username})")
        await client.disconnect()

if __name__ == "__main__":
    asyncio.run(main())