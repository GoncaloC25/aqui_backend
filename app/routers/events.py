import uuid
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session, selectinload
from pathlib import Path

from app.deps import get_db, get_current_user
from app.models import Event, EventImage, Account
from app.schemas import EventOut, EventCreate, EventImageCreate, EventImageOut, AccountPublic
from app.utils import absolute_url

router = APIRouter(prefix="/events", tags=["events"])

ALLOWED_TYPES = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}
MAX_BYTES = 8 * 1024 * 1024  # 8MB

UPLOAD_ROOT = Path("uploads")
EVENT_DIR = UPLOAD_ROOT / "events"
EVENT_DIR.mkdir(parents=True, exist_ok=True)

@router.get("", response_model=list[EventOut])
def list_events(db: Session = Depends(get_db)):
    rows = db.query(Event).options(selectinload(Event.creator), selectinload(Event.images)).order_by(Event.starts_at.asc()).all()
    out = []
    for e in rows:
        out.append(EventOut(
            id=e.id, 
            created_at=e.created_at, 
            starts_at=e.starts_at, 
            ends_at=e.ends_at,
            title=e.title, 
            small_header=e.small_header,
            description=e.description,
            creator=AccountPublic(
                id=e.creator.id,
                name=e.creator.name,
                surname=e.creator.surname,
                profile_pic_url=e.creator.profile_pic_url
            ),
            images=[EventImageOut(id=img.id, url=absolute_url(img.url), position=img.position) for img in e.images]
        ))
    return out

@router.get("/{event_id}", response_model=EventOut)
def get_event(event_id: str, db: Session = Depends(get_db)):
    e = db.query(Event).options(selectinload(Event.images)).filter(Event.id == event_id).first()
    if not e:
        raise HTTPException(404, "Event not found")
    return EventOut(
        id=e.id, 
        created_at=e.created_at, 
        starts_at=e.starts_at, 
        ends_at=e.ends_at,
        title=e.title, 
        small_header=e.small_header,
        description=e.description,
        creator=AccountPublic(
            id=e.creator.id,
            name=e.creator.name,
            surname=e.creator.surname,
            profile_pic_url=e.creator.profile_pic_url
        ),
        images=[EventImageOut(id=img.id, url=absolute_url(img.url), position=img.position) for img in e.images]
    )

@router.post("", response_model=EventOut)
def create_event(payload: EventCreate, db: Session = Depends(get_db), user: Account = Depends(get_current_user)):
    if payload.ends_at < payload.starts_at:
        raise HTTPException(400, "ends_at must be >= starts_at")

    e = Event(
        id=str(uuid.uuid4()),
        starts_at=payload.starts_at,
        ends_at=payload.ends_at,
        title=payload.title,
        small_header=payload.small_header,
        description=payload.description,
        created_by=user.id
    )
    db.add(e)
    db.commit()
    db.refresh(e)
    return EventOut(
        id=e.id, 
        created_at=e.created_at, 
        starts_at=e.starts_at, 
        ends_at=e.ends_at,
        title=e.title, 
        small_header=e.small_header,
        description=e.description, 
        creator=AccountPublic(
            id=e.creator.id,
            name=e.creator.name,
            surname=e.creator.surname,
            profile_pic_url=e.creator.profile_pic_url
        ), 
        images=[]
    )


@router.post("/{event_id}/images/upload")
async def upload_event_image(
    event_id: str,
    file: UploadFile = File(...),
    position: int = 0,
    db: Session = Depends(get_db),
    user: Account = Depends(get_current_user),
):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(404, "Event not found")

    # allow creator or admin
    if event.created_by != user.id and user.role.value != "ADMIN":
        raise HTTPException(403, "Not allowed")

    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(400, f"Unsupported type {file.content_type}")

    data = await file.read()
    if len(data) > MAX_BYTES:
        raise HTTPException(400, "File too large (max 8MB)")

    ext = ALLOWED_TYPES[file.content_type]
    filename = f"{uuid.uuid4()}{ext}"
    path = EVENT_DIR / filename
    path.write_bytes(data)

    url = f"/uploads/events/{filename}"  # relative URL served by StaticFiles

    img = EventImage(
        id=str(uuid.uuid4()),
        event_id=event_id,
        url=url,
        position=position,
    )
    db.add(img)
    db.commit()
    db.refresh(img)

    return {"id": img.id, "url": img.url, "position": img.position}

# @router.post("/{event_id}/images", response_model=EventImageOut)
# def add_event_image(event_id: str, payload: EventImageCreate, db: Session = Depends(get_db), user: Account = Depends(get_current_user)):
#     e = db.query(Event).filter(Event.id == event_id).first()
#     if not e:
#         raise HTTPException(404, "Event not found")
# 
#     # simple rule: creator (or you can expand to admin too)
#     if e.created_by != user.id and user.role.value != "ADMIN":
#         raise HTTPException(403, "Not allowed")
# 
#     img = EventImage(
#         id=str(uuid.uuid4()),
#         event_id=event_id,
#         url=payload.url,
#         position=payload.position,
#     )
#     db.add(img)
#     db.commit()
#     db.refresh(img)
#     return EventImageOut(id=img.id, url=img.url, position=img.position)
