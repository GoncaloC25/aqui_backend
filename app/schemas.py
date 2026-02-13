from datetime import datetime
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List

# -------- Auth --------
class RegisterIn(BaseModel):
    email: EmailStr
    name: str
    surname: str
    password: str = Field(min_length=6)

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"

class AccountOut(BaseModel):
    id: str
    role: str
    email: EmailStr
    name: str
    surname: str
    profile_pic_url: Optional[str] = None

class AccountPublic(BaseModel):
    id: str
    name: str
    surname: str
    profile_pic_url: Optional[str] = None

# -------- Markers --------
class MarkerOut(BaseModel):
    id: str
    name: str
    type: str
    latitude: float
    longitude: float

class MarkerCreate(BaseModel):
    name: str
    type: str
    latitude: float
    longitude: float

# -------- Events --------
class EventImageOut(BaseModel):
    id: str
    url: str
    position: int

class EventOut(BaseModel):
    id: str
    creator: AccountPublic
    starts_at: datetime
    ends_at: datetime
    title: str
    small_header: str
    description: str
    images: List[EventImageOut] = []

class EventCreate(BaseModel):
    starts_at: datetime
    ends_at: datetime
    title: str
    small_header: str
    description: str

class EventImageCreate(BaseModel):
    url: str
    position: int = 0

# -------- Chat --------
class ChatRoomOut(BaseModel):
    id: str
    slug: str
    title: str
    mode: str

class ChatMessageOut(BaseModel):
    id: str
    room_id: str
    sender_id: str
    sent_at: datetime
    content: str

class ChatMessageCreate(BaseModel):
    content: str
