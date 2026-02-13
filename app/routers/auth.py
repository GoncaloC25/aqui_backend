import uuid
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.deps import get_db, get_current_user
from app.models import Account, AccountRole
from app.schemas import RegisterIn, TokenOut, AccountOut
from app.auth import hash_password, verify_password, create_access_token

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=AccountOut)
def register(payload: RegisterIn, db: Session = Depends(get_db)):
    exists = db.query(Account).filter(Account.email == payload.email).first()
    if exists:
        raise HTTPException(409, "Email already registered")

    print("DEBUG password repr:", repr(payload.password))
    print("DEBUG password bytes:", len(payload.password.encode("utf-8")))
    user = Account(
        id=str(uuid.uuid4()),
        role=AccountRole.MEMBER,
        email=payload.email,
        name=payload.name,
        surname=payload.surname,
        password_hash=hash_password(payload.password),
        profile_pic_url=None,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return AccountOut(
        id=user.id, role=user.role.value, email=user.email, name=user.name, surname=user.surname,
        profile_pic_url=user.profile_pic_url
    )

@router.post("/login", response_model=TokenOut)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(Account).filter(Account.email == form.username).first()
    if not user or not verify_password(form.password, user.password_hash):
        raise HTTPException(401, "Invalid credentials")

    token = create_access_token(subject=user.id)
    return TokenOut(access_token=token)

@router.get("/me", response_model=AccountOut)
def me(user: Account = Depends(get_current_user)):
    return AccountOut(
        id=user.id, role=user.role.value, email=user.email, name=user.name,
        surname=user.surname, profile_pic_url=user.profile_pic_url
    )
