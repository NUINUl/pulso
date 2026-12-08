"""Sign up, log in and log out."""
import secrets

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from api.schemas import LoginIn, RegisterIn, UserOut
from api.security import get_current_user, hash_password, verify_password
from core.db import get_db
from core.models import User
from core.plans import limits_for

router = APIRouter(prefix="/auth", tags=["auth"])


def make_slug(email: str) -> str:
    # "axel@mail.com" -> "axel-3f9a2c"; the suffix avoids collisions between users
    base = "".join(c for c in email.split("@")[0].lower() if c.isalnum())[:20] or "user"
    return f"{base}-{secrets.token_hex(3)}"


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(data: RegisterIn, request: Request, db: Session = Depends(get_db)) -> User:
    email = data.email.lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already registered")
    user = User(email=email, password_hash=hash_password(data.password), status_slug=make_slug(email))
    db.add(user)
    db.commit()
    request.session["user_id"] = user.id  # logged in right away
    return user


@router.post("/login", response_model=UserOut)
def login(data: LoginIn, request: Request, db: Session = Depends(get_db)) -> User:
    user = db.scalar(select(User).where(User.email == data.email.lower()))
    # Same message whether the email or the password is wrong: does not reveal which emails exist
    if user is None or not verify_password(data.password, user.password_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid email or password")
    request.session["user_id"] = user.id
    return user


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(request: Request) -> None:
    request.session.clear()


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)) -> UserOut:
    limits = limits_for(user.plan)
    # Includes the plan limits so the frontend can show "3/5 monitors" without hardcoding them
    return UserOut.model_validate(user).model_copy(
        update={"max_monitors": limits.max_monitors, "min_interval_seconds": limits.min_interval_seconds}
    )
