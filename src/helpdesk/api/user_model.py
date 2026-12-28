from sqlalchemy import Column, Integer, String, Boolean
from src.helpdesk.api.database import Base


class User(Base):

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    employee_id = Column(
        String(100),
        unique=True,
        index=True,
        nullable=False
    )

    full_name = Column(String(150), nullable=False)

    password_hash = Column(String(255), nullable=False)

    role = Column(String(20), nullable=False)

    is_active = Column(Boolean, default=True, nullable=False)