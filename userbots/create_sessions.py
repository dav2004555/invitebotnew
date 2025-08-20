from telethon import TelegramClient
import asyncio
import os

API_ID =28111482 
API_HASH ='bd8ee63c496ac8a31eb7f75c960110ce'

sessions = [
    "user1.session",
    "user2.session",
    "user3.session"
]

ACCOUNTS_DIR = os.path.join(os.path.dirname(__file__), "accounts")
os.makedirs(ACCOUNTS_DIR, exist_ok=True)

async def main():
    for session_name in sessions:
        session_path = os.path.join(ACCOUNTS_DIR, session_name)
        print(f"Создаём сессию: {session_path}")
        client = TelegramClient(session_path, API_ID, API_HASH)
        await client.start()
        print(f"Сессия {session_path} готова!")
        await client.disconnect()

if __name__ == "__main__":
    asyncio.run(main())