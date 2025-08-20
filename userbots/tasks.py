import asyncio
import random
from datetime import datetime
from telethon import errors
from db.database import SessionLocal
from db.models import Invite
from config import INVITES_LIMIT_PER_DAY, PAUSE_BETWEEN_INVITES
from userbots.bot_manager import userbot_manager


class InviteTask:
    def __init__(self):
        self.db = SessionLocal()

    async def run(self, group_link):
        # Проверяем, что главный бот админ
        try:
            await userbot_manager.ensure_bot_is_admin(group_link)
        except errors.ChatAdminRequiredError:
            print("⚠️ Главный бот не админ! Добавьте меня и дайте права администратора.")
            return

        # Подключаем все юзерботы
        await userbot_manager.start_all()

        # Делаем всех юзерботов админами
        await userbot_manager.promote_userbots_to_admin(group_link)

        # Получаем всех пользователей на приглашение
        pending_invites = self.db.query(Invite).filter(Invite.status == "pending").all()

        for invite in pending_invites:
            added = False
            for acc in userbot_manager.accounts:
                if acc["invites_today"] >= INVITES_LIMIT_PER_DAY:
                    continue
                try:
                    await userbot_manager.invite_to_group(acc["client"], group_link, invite.username)
                    invite.status = "sent"
                    self.db.commit()
                    acc["invites_today"] += 1
                    acc["last_used"] = datetime.now()
                    added = True
                    print(f"{invite.username} добавлен аккаунтом {acc['client'].session.filename}")
                    await asyncio.sleep(PAUSE_BETWEEN_INVITES + random.randint(0, 5))
                    break
                except errors.UserPrivacyRestrictedError:
                    invite.status = "failed"
                    self.db.commit()
                    print(f"{invite.username} не добавлен (privacy)")
                    added = True
                    break
                except errors.UserAlreadyParticipantError:
                    invite.status = "sent"
                    self.db.commit()
                    print(f"{invite.username} уже в группе")
                    added = True
                    break
                except errors.UserNotMutualContactError:
                    invite.status = "failed"
                    self.db.commit()
                    print(f"{invite.username} не взаимный контакт")
                    added = True
                    break
                except Exception as e:
                    print(f"Ошибка {invite.username}: {e}")
                    continue

            if not added:
                print(f"Все аккаунты достигли лимита, оставляем {invite.username} на потом")