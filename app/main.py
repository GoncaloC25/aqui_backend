import uuid
from fastapi import FastAPI
from sqlalchemy.orm import Session
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from app.db import Base, engine, SessionLocal
from app.models import ChatRoom, ChatRoomMode
from app.routers import auth, markers, events, chat

app = FastAPI(title="Backend Aqui")

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")

# Create tables (dev-only; in prod use alembic)
Base.metadata.create_all(bind=engine)

@app.on_event("startup")
def seed_rooms():
    db: Session = SessionLocal()
    try:
        def ensure(slug: str, title: str, mode: ChatRoomMode):
            existing = db.query(ChatRoom).filter(ChatRoom.slug == slug).first()
            if not existing:
                db.add(ChatRoom(
                    id=str(uuid.uuid4()),
                    slug=slug,
                    title=title,
                    mode=mode,
                ))
        ensure("ANNOUNCEMENTS", "Announcements", ChatRoomMode.ADMIN_ONLY)
        ensure("COMMUNITY", "Community", ChatRoomMode.EVERYONE)
        db.commit()
    finally:
        db.close()

app.include_router(auth.router)
app.include_router(markers.router)
app.include_router(events.router)
app.include_router(chat.router)
