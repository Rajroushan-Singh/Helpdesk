from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from src.helpdesk.api.auth_dependencies import get_db, get_current_user
from src.helpdesk.api.user_model import User
from src.helpdesk.api.security import (
    verify_password,
    create_access_token
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


class LoginRequest(BaseModel):

    employee_id: str = Field(min_length=1)
    password: str = Field(min_length=1)


@router.post("/login")
def login(
    request: LoginRequest,
    db: Session = Depends(get_db)
):

    user = db.query(User).filter(
        User.employee_id == request.employee_id
    ).first()

    if (
        not user
        or not user.is_active
        or not verify_password(
            request.password,
            user.password_hash
        )
    ):

        raise HTTPException(
            status_code=401,
            detail="Invalid employee ID or password"
        )

    access_token = create_access_token(user)

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "employee_id": user.employee_id,
            "full_name": user.full_name,
            "role": user.role
        }
    }


@router.get("/me")
def get_profile(
    current_user: User = Depends(get_current_user)
):

    return {
        "employee_id": current_user.employee_id,
        "full_name": current_user.full_name,
        "role": current_user.role
    }