from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from db.database import Base, engine  # импортируем Base и engine сразу

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    tg_id = Column(String, unique=True, index=True)
    username = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

class Group(Base):
    __tablename__ = "groups"
    id = Column(Integer, primary_key=True, index=True)
    chat_id = Column(String, unique=True)
    title = Column(String)
    owner_id = Column(Integer, ForeignKey("users.id"))

class Campaign(Base):
    __tablename__ = "campaigns"
    id = Column(Integer, primary_key=True, index=True)
    group_id = Column(Integer, ForeignKey("groups.id"))
    name = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

class Invite(Base):
    __tablename__ = "invites"
    id = Column(Integer, primary_key=True, index=True)
    campaign_id = Column(Integer, ForeignKey("campaigns.id"))
    username = Column(String)
    status = Column(String, default="pending")  # pending, sent, failed
    created_at = Column(DateTime, default=datetime.utcnow)

class Account(Base):
    __tablename__ = "accounts"
    id = Column(Integer, primary_key=True, index=True)
    session_path = Column(String, unique=True)
    last_used = Column(DateTime, default=datetime.utcnow)
    invites_today = Column(Integer, default=0)

# Создаём все таблицы
if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    print("Таблицы созданы")