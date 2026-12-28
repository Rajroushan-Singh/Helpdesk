from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    JSON,
)

from src.helpdesk.api.database import Base


class Ticket(Base):

    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)

    ticket_id = Column(
        String(100),
        unique=True,
        index=True,
        nullable=False
    )

    employee_id = Column(String(100), nullable=True)

    subject = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)

    status = Column(
        String(50),
        default="PROCESSING",
        nullable=False
    )

    ticket_intelligence = Column(JSON, nullable=True)
    clarification_result = Column(JSON, nullable=True)
    knowledge_result = Column(JSON, nullable=True)
    action_result = Column(JSON, nullable=True)
    approval_result = Column(JSON, nullable=True)
    escalation_result = Column(JSON, nullable=True)

    # Human escalation management
    assigned_agent_id = Column(Integer, nullable=True)

    escalation_status = Column(
        String(30),
        default="OPEN",
        nullable=True
    )

    resolution_notes = Column(Text, nullable=True)

    assigned_at = Column(DateTime(timezone=True), nullable=True)

    resolved_at = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )