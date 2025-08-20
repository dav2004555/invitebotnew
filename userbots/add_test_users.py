import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db.database import SessionLocal
from db.models import Invite, Campaign

db = SessionLocal()

# Предположим, у нас есть кампания с id=1
campaign_id = 1

# Список тестовых username
test_users = ['pr_chanel_new', 'nsdndnnnn', 'pr_chanel_new']

added_count = 0
for username in test_users:
    exists = db.query(Invite).filter(Invite.username == username, Invite.campaign_id == campaign_id).first()
    if not exists:
        db.add(Invite(username=username, status="pending", campaign_id=campaign_id))
        added_count += 1

db.commit()
db.close()

print(f"Добавлено {added_count} тестовых пользователей в кампанию {campaign_id}")