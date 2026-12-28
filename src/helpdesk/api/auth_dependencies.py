from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from src.helpdesk.api.database import SessionLocal
from src.helpdesk.api.user_model import User
from src.helpdesk.api.security import decode_access_token


bearer_scheme = HTTPBearer()


def get_db():

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db)
):

    token = credentials.credentials

    payload = decode_access_token(token)

    user_id = payload.get("sub")

    if not user_id:
        raise HTTPException(
            status_code=401,
            detail="Invalid token payload"
        )

    try:
        user_id = int(user_id)
    except (TypeError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Invalid token payload"
        )

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user or not user.is_active:
        raise HTTPException(
            status_code=401,
            detail="User not found or inactive"
        )

    return user


def require_admin(
    current_user: User = Depends(get_current_user)
):

    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator access required"
        )

    return current_user


def require_support_agent(
    current_user: User = Depends(get_current_user)
):

    if current_user.role != "support_agent":
        raise HTTPException(
            status_code=403,
            detail="Support agent access required"
        )

    return current_user


def require_admin_or_support_agent(
    current_user: User = Depends(get_current_user)
):

    if current_user.role not in ["admin", "support_agent"]:
        raise HTTPException(
            status_code=403,
            detail="Access denied"
        )

    return current_user