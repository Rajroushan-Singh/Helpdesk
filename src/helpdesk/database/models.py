
from datetime import datetime, timezone

from sqlalchemy import Column, String, Text, DateTime

from src.helpdesk.database.connection import Base


class Ticket(Base):

    __tablename__ = "tickets"

    ticket_id = Column(
        String(36),
        primary_key=True,
        index=True
    )

    employee_id = Column(
        String(50),
        nullable=True
    )

    subject = Column(
        String(255),
        nullable=False
    )

    description = Column(
        Text,
        nullable=False
    )

    category = Column(
        String(100),
        nullable=True
    )

    priority = Column(
        String(20),
        nullable=True
    )

    status = Column(
        String(50),
        nullable=False,
        default="SUBMITTED"
    )

    approval_status = Column(
        String(50),
        nullable=True
    )

    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc)
    )

    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )
