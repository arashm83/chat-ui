from sqlalchemy import create_engine, Column, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from datetime import datetime, timezone
import uuid

DATABASE_URL = "sqlite:///chat_app.db"

Base = declarative_base()
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)

# Models
class Chat(Base):
    __tablename__ = "chats"
    id = Column(String, primary_key=True, index=True)
    title = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.now(timezone.utc))
    messages = relationship("Message", back_populates="chat", cascade="all, delete-orphan")

class Message(Base):
    __tablename__ = "messages"
    id = Column(String, primary_key=True, index=True)
    chat_id = Column(String, ForeignKey("chats.id"))
    role = Column(String, nullable=False)
    content = Column(Text, nullable=True)
    file_path = Column(String, nullable=True)
    time = Column(DateTime, default=datetime.now(timezone.utc))
    chat = relationship("Chat", back_populates="messages")

# Create tables
Base.metadata.create_all(bind=engine)

# CRUD functions
def create_chat(title: str):
    db = SessionLocal()
    chat_id = str(uuid.uuid4())
    new_chat = Chat(id=chat_id, title=title)
    db.add(new_chat)
    db.commit()
    db.refresh(new_chat)
    db.close()
    return chat_id

def get_all_chats():
    db = SessionLocal()
    chats = db.query(Chat).order_by(Chat.created_at.desc()).all()
    db.close()
    return chats

def delete_chat(chat_id: str):
    db = SessionLocal()
    chat = db.query(Chat).filter(Chat.id == chat_id).first()
    if chat:
        db.delete(chat)
        db.commit()
    db.close()

def get_messages(chat_id: str):
    db = SessionLocal()
    messages = db.query(Message).filter(Message.chat_id == chat_id).order_by(Message.time.asc()).all()
    db.close()
    return messages

def add_message(chat_id: str, role: str, content: str = None, file_path: str = None):
    db = SessionLocal()
    msg_id = str(uuid.uuid4())
    new_message = Message(id=msg_id, chat_id=chat_id, role=role, content=content, file_path=file_path)
    db.add(new_message)
    db.commit()
    db.refresh(new_message)
    db.close()

