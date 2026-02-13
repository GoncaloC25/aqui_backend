import uuid
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.deps import get_db, get_current_user
from app.models import ChatRoom, ChatMessage, ChatRoomMode, Account
from app.schemas import ChatRoomOut, ChatMessageOut, ChatMessageCreate

router = APIRouter(prefix="/chat", tags=["chat"])

@router.get("/rooms", response_model=list[ChatRoomOut])
def list_rooms(db: Session = Depends(get_db)):
    rooms = db.query(ChatRoom).order_by(ChatRoom.title.asc()).all()
    return [ChatRoomOut(id=r.id, slug=r.slug, title=r.title, mode=r.mode.value) for r in rooms]

@router.get("/rooms/{slug}/messages", response_model=list[ChatMessageOut])
def get_messages(
    slug: str,
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    room = db.query(ChatRoom).filter(ChatRoom.slug == slug).first()
    if not room:
        raise HTTPException(404, "Room not found")

    msgs = (
        db.query(ChatMessage)
        .filter(ChatMessage.room_id == room.id)
        .order_by(ChatMessage.sent_at.desc())
        .limit(limit)
        .all()
    )
    # return chronological order
    msgs.reverse()
    return [ChatMessageOut(id=m.id, room_id=m.room_id, sender_id=m.sender_id, sent_at=m.sent_at, content=m.content) for m in msgs]

@router.post("/rooms/{slug}/messages", response_model=ChatMessageOut)
def send_message(
    slug: str,
    payload: ChatMessageCreate,
    db: Session = Depends(get_db),
    user: Account = Depends(get_current_user),
):
    room = db.query(ChatRoom).filter(ChatRoom.slug == slug).first()
    if not room:
        raise HTTPException(404, "Room not found")

    if room.mode == ChatRoomMode.ADMIN_ONLY and user.role.value != "ADMIN":
        raise HTTPException(403, "Only admins can send messages in this room")

    msg = ChatMessage(
        id=str(uuid.uuid4()),
        room_id=room.id,
        sender_id=user.id,
        content=payload.content,
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return ChatMessageOut(id=msg.id, room_id=msg.room_id, sender_id=msg.sender_id, sent_at=msg.sent_at, content=msg.content)
