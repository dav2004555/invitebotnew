import asyncio
import random
from datetime import datetime
from telethon import TelegramClient, errors
from telethon.tl.functions.channels import GetFullChannelRequest, EditAdminRequest, InviteToChannelRequest
from telethon.tl.types import ChatAdminRights
from telethon.errors import PeerFloodError, FloodWaitError
from db.database import SessionLocal
from db.models import Invite
from utils.logger import logger
from config import USERBOTS_SESSIONS, API_ID, API_HASH, INVITES_LIMIT_PER_DAY, PAUSE_BETWEEN_INVITES


class UserBotManager:
    def __init__(self, accounts):
        """
        accounts = [{"client": TelegramClient, "invites_today": 0, "last_used": None}]
        """
        self.accounts = accounts
        self.initialized = False  # юзерботы ещё не подключены

    async def start_all(self):
        """Первое подключение всех юзерботов"""
        if not self.initialized:
            for acc in self.accounts:
                await acc["client"].start()
            self.initialized = True
            logger.info("Все юзерботы подключены")

    async def ensure_connected(self):
        """Переподключает юзерботов, если они отвалились"""
        for acc in self.accounts:
            client = acc["client"]
            if not client.is_connected():
                try:
                    await client.connect()
                    logger.info(f"{client.session.filename} был переподключен")
                except Exception as e:
                    logger.error(f"Ошибка переподключения {client.session.filename}: {e}")

    async def ensure_bot_is_admin(self, group_link):
        """Проверяем, что хотя бы главный бот админ"""
        main_client = self.accounts[0]["client"]
        full_group = await main_client(GetFullChannelRequest(group_link))
        me = await main_client.get_me()
        if not getattr(full_group.full_chat, "participants_count", None):
            logger.warning("Не удалось получить участников группы, возможно нужны права")
        if hasattr(full_group.full_chat, "admins"):
            admins = [a.user_id for a in full_group.full_chat.admins]
            if me.id not in admins:
                raise errors.ChatAdminRequiredError("Главный бот должен быть админом в группе")

    async def promote_userbots_to_admin(self, group_link):
        """Делаем всех юзерботов админами"""
        main_client = self.accounts[0]["client"]
        full_group = await main_client(GetFullChannelRequest(group_link))
        rights = ChatAdminRights(
            add_admins=True,
            ban_users=True,
            invite_users=True,
            change_info=True,
            delete_messages=True,
            pin_messages=True
        )
        for acc in self.accounts[1:]:  # пропускаем главного бота
            try:
                me = await acc["client"].get_me()
                await main_client(EditAdminRequest(
                    channel=full_group.chats[0],
                    user_id=me,
                    admin_rights=rights,
                    rank="UserBot"
                ))
                logger.info(f"{acc['client'].session.filename} стал админом")
            except errors.ChatAdminRequiredError:
                logger.warning(f"{acc['client'].session.filename} не может быть админом — нет прав у главного бота")
            except Exception as e:
                logger.error(f"Ошибка при назначении админом {acc['client'].session.filename}: {e}")

    async def invite_users(self, group_link):
        """Приглашаем пользователей из базы"""
        if not self.initialized:
            logger.warning("Юзерботы ещё не подключены, сначала вызови start_all()")
            return

        db = SessionLocal()
        pending_invites = db.query(Invite).filter(Invite.status == "pending").all()

        for invite in pending_invites:
            added = False
            for acc in self.accounts:
                if acc["invites_today"] >= INVITES_LIMIT_PER_DAY:
                    logger.info(f"{acc['client'].session.filename} достиг лимита приглашений")
                    continue
                try:
                    await self.invite_to_group(acc["client"], group_link, invite.username)
                    invite.status = "sent"
                    db.commit()
                    acc["invites_today"] += 1
                    acc["last_used"] = datetime.now()
                    added = True
                    logger.info(f"{invite.username} добавлен аккаунтом {acc['client'].session.filename}")
                    await asyncio.sleep(PAUSE_BETWEEN_INVITES + random.randint(0, 5))
                    break
                except (errors.UserPrivacyRestrictedError, errors.UserNotMutualContactError):
                    invite.status = "failed"
                    db.commit()
                    logger.warning(f"{invite.username} не добавлен (privacy)")
                    added = True
                    break
                except errors.UserAlreadyParticipantError:
                    invite.status = "sent"
                    db.commit()
                    logger.info(f"{invite.username} уже в группе")
                    added = True
                    break
                except (PeerFloodError, FloodWaitError) as e:
                    logger.error(f"Телеграм заблокировал добавления: {e}")
                    return  # стопаем все добавления
                except Exception as e:
                    logger.error(f"Ошибка {invite.username}: {e}")
                    continue

            if not added:
                logger.info(f"Все аккаунты достигли лимита, оставляем {invite.username} на потом")

    async def invite_to_group(self, client, group_link, username):
        """Приглашение конкретного пользователя в группу"""
        full_group = await client(GetFullChannelRequest(group_link))
        try:
            await client(InviteToChannelRequest(channel=full_group.chats[0], users=[username]))
        except errors.UserAlreadyParticipantError:
            pass
        except errors.UserPrivacyRestrictedError:
            raise
        except Exception as e:
            raise e


# Создаём экземпляр менеджера
accounts = []
for session in USERBOTS_SESSIONS:
    client = TelegramClient(session, API_ID, API_HASH)
    accounts.append({"client": client, "invites_today": 0, "last_used": None})

userbot_manager = UserBotManager(accounts)