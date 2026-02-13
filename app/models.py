import enum
from sqlalchemy import (
    String, Text, Enum, ForeignKey, DateTime, Integer, Float, func, CheckConstraint, UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db import Base

class AccountRole(str, enum.Enum):
    ADMIN = "ADMIN"
    MEMBER = "MEMBER"

class ChatRoomMode(str, enum.Enum):
    ADMIN_ONLY = "ADMIN_ONLY"
    EVERYONE = "EVERYONE"

class Account(Base):
    __tablename__ = "accounts"

    id: Mapped[str] = mapped_column(String, primary_key=True)  # use UUID in prod if you want
    role: Mapped[AccountRole] = mapped_column(Enum(AccountRole), default=AccountRole.MEMBER, nullable=False)
    email: Mapped[str] = mapped_column(String, nullable=False, unique=True, index=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    surname: Mapped[str] = mapped_column(String, nullable=False)
    password_hash: Mapped[str] = mapped_column(String, nullable=False)
    profile_pic_url: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    events = relationship("Event", back_populates="creator")
    messages = relationship("ChatMessage", back_populates="sender")

class Marker(Base):
    __tablename__ = "markers"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    type: Mapped[str] = mapped_column(String, nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

class Event(Base):
    __tablename__ = "events"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    starts_at: Mapped[str] = mapped_column(DateTime(timezone=True), nullable=False)
    ends_at: Mapped[str] = mapped_column(DateTime(timezone=True), nullable=False)
    created_by: Mapped[str] = mapped_column(ForeignKey("accounts.id"), nullable=False)

    title: Mapped[str] = mapped_column(String, nullable=False)
    small_header: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)

    creator = relationship("Account", back_populates="events")
    images = relationship("EventImage", back_populates="event", cascade="all, delete-orphan")

    __table_args__ = (
        CheckConstraint("ends_at >= starts_at", name="check_event_time"),
    )

class EventImage(Base):
    __tablename__ = "event_images"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    event_id: Mapped[str] = mapped_column(ForeignKey("events.id", ondelete="CASCADE"), nullable=False, index=True)
    url: Mapped[str] = mapped_column(String, nullable=False)
    position: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    event = relationship("Event", back_populates="images")

class ChatRoom(Base):
    __tablename__ = "chat_rooms"
    __table_args__ = (UniqueConstraint("slug", name="uq_chat_room_slug"),)

    id: Mapped[str] = mapped_column(String, primary_key=True)
    slug: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    title: Mapped[str] = mapped_column(String, nullable=False)
    mode: Mapped[ChatRoomMode] = mapped_column(Enum(ChatRoomMode), nullable=False)
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    messages = relationship("ChatMessage", back_populates="room")

class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    room_id: Mapped[str] = mapped_column(ForeignKey("chat_rooms.id", ondelete="CASCADE"), nullable=False, index=True)
    sender_id: Mapped[str] = mapped_column(ForeignKey("accounts.id"), nullable=False, index=True)
    sent_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)

    room = relationship("ChatRoom", back_populates="messages")
    sender = relationship("Account", back_populates="messages")
