"""Password hashing and the logged-in user."""
import bcrypt
from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from core.db import get_db
from core.models import User


def hash_password(password: str) -> str:
    # bcrypt adds a random salt: two users with the same password get different hashes
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode(), password_hash.encode())


def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    """Dependency: returns the user from the session cookie or responds 401."""
    user_id = request.session.get("user_id")
    user = db.get(User, user_id) if user_id else None
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Please log in")
    return user
