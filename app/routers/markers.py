import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.deps import get_db, require_admin
from app.models import Marker
from app.schemas import MarkerOut, MarkerCreate

router = APIRouter(prefix="/markers", tags=["markers"])

@router.get("", response_model=list[MarkerOut])
def list_markers(db: Session = Depends(get_db)):
    rows = db.query(Marker).all()
    return [MarkerOut(**r.__dict__) for r in rows]

@router.post("", response_model=MarkerOut)
def create_marker(payload: MarkerCreate, db: Session = Depends(get_db), _admin=Depends(require_admin)):
    m = Marker(
        id=str(uuid.uuid4()),
        name=payload.name,
        type=payload.type,
        latitude=payload.latitude,
        longitude=payload.longitude,
    )
    db.add(m)
    db.commit()
    db.refresh(m)
    return MarkerOut(**m.__dict__)
