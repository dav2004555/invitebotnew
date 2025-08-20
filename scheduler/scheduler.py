import asyncio
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from telethon import errors
from utils.logger import logger
from userbots.bot_manager import userbot_manager

scheduler_running = False
scheduler_task = None
current_group_link = None  # ссылка на группу, полученная от пользователя


async def schedule_invites():
    global current_group_link
    if not scheduler_running or not current_group_link:
        logger.info("Планировщик приостановлен или нет ссылки на группу")
        return
    try:
        # Гарантируем, что все юзерботы подключены
        await userbot_manager.ensure_connected()

        # Проверка: бот админ?
        await userbot_manager.ensure_bot_is_admin(current_group_link)

        # Превращаем юзерботов в админов
        await userbot_manager.promote_userbots_to_admin(current_group_link)

        # Запуск юзерботов на добавление участников
        await userbot_manager.invite_users(current_group_link)

        logger.info("Задача приглашений выполнена успешно")
    except errors.ChatAdminRequiredError:
        logger.warning("Бот не админ! Пользователю нужно дать права администратора.")
    except Exception as e:
        logger.error(f"Ошибка в пригласительной задаче: {e}")


async def start_scheduler(group_link):
    global current_group_link
    current_group_link = group_link

    await userbot_manager.start_all()  # первый запуск/логин
    await userbot_manager.ensure_connected()  # сразу перепроверим коннект

    scheduler = AsyncIOScheduler()
    scheduler.add_job(lambda: asyncio.create_task(schedule_invites()), 'interval', minutes=5)
    scheduler.start()

    logger.info(f"Планировщик запущен для группы {group_link}")
    while scheduler_running:
        await asyncio.sleep(10)
    logger.info("Планировщик остановлен")


def start_invites(group_link):
    global scheduler_running, scheduler_task
    scheduler_running = True
    if scheduler_task is None or scheduler_task.done():
        scheduler_task = asyncio.create_task(start_scheduler(group_link))
    logger.info("Планировщик включён")


def stop_invites():
    global scheduler_running
    scheduler_running = False
    logger.info("Планировщик выключен")