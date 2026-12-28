
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal
from uuid import uuid4

import os

from fastapi import FastAPI, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command

from src.helpdesk.api.database import Base, engine, SessionLocal
from src.helpdesk.api.models import Ticket
from src.helpdesk.api.user_model import User
from src.helpdesk.api.auth_routes import router as auth_router
from src.helpdesk.api.auth_dependencies import (
    get_current_user,
    require_admin,
    require_support_agent,
    require_admin_or_support_agent,
    get_db,
)
from src.helpdesk.api.security import hash_password

from src.helpdesk.graphs.support_graph import create_support_graph


# --------------------------------------------------
# PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = PROJECT_ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

CHECKPOINT_DB_PATH = DATA_DIR / "langgraph_checkpoints.sqlite"


# --------------------------------------------------
# REQUEST SCHEMAS
# --------------------------------------------------

class TicketRequest(BaseModel):
    subject: str = Field(min_length=3, max_length=255)
    description: str = Field(min_length=5, max_length=5000)


class ApprovalRequest(BaseModel):
    decision: Literal["approve", "reject"]


class ClarificationRequest(BaseModel):
    response: str = Field(min_length=2, max_length=2000)


class CreateSupportAgentRequest(BaseModel):
    employee_id: str = Field(min_length=1, max_length=100)
    full_name: str = Field(min_length=2, max_length=150)
    password: str = Field(min_length=8, max_length=128)


class AssignEscalationRequest(BaseModel):
    agent_id: int


class UpdateEscalationRequest(BaseModel):
    status: Literal["IN_PROGRESS", "RESOLVED"]
    resolution_notes: str | None = Field(
        default=None,
        max_length=5000
    )


# --------------------------------------------------
# INTERRUPT HELPERS
# --------------------------------------------------

def _get_interrupt_value(interrupt_item):
    """
    Supports both:
    1. Real LangGraph Interrupt objects containing .value
    2. Dictionary interrupts returned by test/mock graphs
    """

    if isinstance(interrupt_item, dict):
        return interrupt_item

    return getattr(interrupt_item, "value", interrupt_item)


def _get_pending_interrupts(snapshot):
    """
    Extract pending interrupt payloads from a LangGraph
    state snapshot.
    """

    if snapshot is None:
        return []

    tasks = getattr(snapshot, "tasks", [])
    pending_interrupts = []

    for task in tasks:
        task_interrupts = getattr(task, "interrupts", [])

        for interrupt_item in task_interrupts:
            pending_interrupts.append(
                _get_interrupt_value(interrupt_item)
            )

    return pending_interrupts


def _get_ticket_status(result):
    """
    Determine the ticket status from the graph result.
    """

    interrupts = result.get("__interrupt__", [])

    if interrupts:
        interrupt_data = _get_interrupt_value(interrupts[0])

        if (
            isinstance(interrupt_data, dict)
            and interrupt_data.get("type") == "clarification"
        ):
            return "CLARIFICATION_PENDING"

        return "APPROVAL_PENDING"

    escalation_result = result.get("escalation_result")

    if (
        escalation_result
        and escalation_result.get("escalated")
    ):
        return "ESCALATED"

    return "COMPLETED"


def _get_interrupt_response(interrupt_data):
    """
    Convert an interrupt payload into an API response.
    """

    if not isinstance(interrupt_data, dict):
        return None

    if interrupt_data.get("type") == "clarification":
        return {
            "type": "clarification_request",
            "message": interrupt_data.get("message"),
            "status": interrupt_data.get("status"),
        }

    return {
        "type": "approval_request",
        "message": interrupt_data.get("message"),
        "status": interrupt_data.get("status"),
    }


# --------------------------------------------------
# LANGSMITH TRACE CONFIGURATION
# --------------------------------------------------

def build_trace_config(ticket_id: str, trigger: str):

    return {
        "configurable": {
            "thread_id": ticket_id
        },
        "run_name": f"helpdesk-{trigger}",
        "tags": [
            "helpdesk",
            "ticket-workflow",
            trigger,
        ],
        "metadata": {
            "ticket_id": ticket_id,
            "workflow": "helpdesk_support",
            "trigger": trigger,
            "environment": os.getenv(
                "APP_ENV",
                "development"
            ),
        },
    }


# --------------------------------------------------
# ESCALATION SERIALIZATION
# --------------------------------------------------

def serialize_escalation(ticket, db):

    agent = None

    if ticket.assigned_agent_id:
        agent = db.query(User).filter(
            User.id == ticket.assigned_agent_id
        ).first()

    return {
        "ticket_id": ticket.ticket_id,
        "employee_id": ticket.employee_id,
        "subject": ticket.subject,
        "description": ticket.description,
        "ticket_status": ticket.status,

        "priority": (
            ticket.ticket_intelligence or {}
        ).get("priority"),

        "escalation_result": ticket.escalation_result,
        "escalation_status": ticket.escalation_status,

        "assigned_agent": (
            {
                "id": agent.id,
                "employee_id": agent.employee_id,
                "full_name": agent.full_name,
            }
            if agent else None
        ),

        "resolution_notes": ticket.resolution_notes,
        "assigned_at": ticket.assigned_at,
        "resolved_at": ticket.resolved_at,
        "created_at": ticket.created_at,
    }


# --------------------------------------------------
# APPLICATION LIFESPAN
# --------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):

    # Create missing database tables.
    # Existing SQLite tables need a migration for new columns.
    Base.metadata.create_all(bind=engine)

    with SqliteSaver.from_conn_string(
        str(CHECKPOINT_DB_PATH)
    ) as checkpointer:

        checkpointer.setup()

        app.state.support_graph = create_support_graph(
            checkpointer=checkpointer
        )

        yield


# --------------------------------------------------
# FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="NeuraDesk API",
    description="Agentic AI IT Helpdesk System",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(auth_router)


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/")
def root():
    return {
        "message": "Welcome to NeuraDesk API"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "NeuraDesk API",
    }


# --------------------------------------------------
# SUBMIT TICKET
# --------------------------------------------------

@app.post("/tickets")
def submit_ticket(
    ticket_request: TicketRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    ticket_id = f"TKT-{uuid4().hex[:8].upper()}"

    db_ticket = Ticket(
        ticket_id=ticket_id,
        employee_id=current_user.employee_id,
        subject=ticket_request.subject,
        description=ticket_request.description,
        status="PROCESSING",
    )

    db.add(db_ticket)
    db.commit()
    db.refresh(db_ticket)

    initial_state = {
        "ticket_id": ticket_id,
        "employee_id": current_user.employee_id,
        "subject": ticket_request.subject,
        "description": ticket_request.description,
    }

    config = build_trace_config(
        ticket_id=ticket_id,
        trigger="ticket-submission",
    )

    try:

        result = app.state.support_graph.invoke(
            initial_state,
            config=config,
        )

        ticket_intelligence = result.get(
            "ticket_intelligence"
        )

        knowledge_result = result.get(
            "knowledge_result"
        )

        action_result = result.get(
            "action_result"
        )

        approval_result = result.get(
            "approval_result"
        )

        escalation_result = result.get(
            "escalation_result"
        )

        clarification_result = result.get(
            "clarification_result"
        )

        ticket_status = _get_ticket_status(result)

        db_ticket.status = ticket_status

        db_ticket.ticket_intelligence = ticket_intelligence
        db_ticket.knowledge_result = knowledge_result
        db_ticket.action_result = action_result
        db_ticket.approval_result = approval_result
        db_ticket.escalation_result = escalation_result
        db_ticket.clarification_result = clarification_result

        if (
            escalation_result
            and escalation_result.get("escalated")
        ):
            db_ticket.escalation_status = "OPEN"

        db.commit()
        db.refresh(db_ticket)

        interrupts = result.get("__interrupt__", [])
        interrupt_response = None

        if interrupts:
            interrupt_data = _get_interrupt_value(
                interrupts[0]
            )

            interrupt_response = _get_interrupt_response(
                interrupt_data
            )

        return {
            "message": "Ticket submitted successfully",
            "ticket_id": db_ticket.ticket_id,
            "employee_id": db_ticket.employee_id,
            "status": db_ticket.status,
            "ticket_intelligence": db_ticket.ticket_intelligence,
            "knowledge_result": db_ticket.knowledge_result,
            "action_result": db_ticket.action_result,
            "approval_result": db_ticket.approval_result,
            "escalation_result": db_ticket.escalation_result,
            "clarification_result": db_ticket.clarification_result,
            "interrupt": interrupt_response,
        }

    except Exception as e:

        db.rollback()

        db_ticket.status = "FAILED"
        db.commit()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ticket processing failed: {str(e)}",
        )


# --------------------------------------------------
# SUBMIT CLARIFICATION RESPONSE
# --------------------------------------------------

@app.post("/tickets/{ticket_id}/clarification")
def submit_clarification(
    ticket_id: str,
    clarification_request: ClarificationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    db_ticket = db.query(Ticket).filter(
        Ticket.ticket_id == ticket_id
    ).first()

    if not db_ticket:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found",
        )

    if (
        current_user.role != "admin"
        and db_ticket.employee_id != current_user.employee_id
    ):
        raise HTTPException(
            status_code=403,
            detail="You cannot access this ticket",
        )

    if db_ticket.status != "CLARIFICATION_PENDING":
        raise HTTPException(
            status_code=409,
            detail="This ticket is not waiting for clarification",
        )

    config = build_trace_config(
        ticket_id=ticket_id,
        trigger="clarification",
    )

    try:

        snapshot = app.state.support_graph.get_state(config)

        pending_interrupts = _get_pending_interrupts(
            snapshot
        )

        if not pending_interrupts:
            raise HTTPException(
                status_code=409,
                detail="No pending clarification request found",
            )

        interrupt_data = pending_interrupts[0]

        if (
            not isinstance(interrupt_data, dict)
            or interrupt_data.get("type") != "clarification"
        ):
            raise HTTPException(
                status_code=409,
                detail="The pending interrupt is not a clarification request",
            )

        result = app.state.support_graph.invoke(
            Command(
                resume={
                    "response": clarification_request.response
                }
            ),
            config=config,
        )

        db_ticket.description = result.get(
            "description",
            db_ticket.description,
        )

        db_ticket.ticket_intelligence = result.get(
            "ticket_intelligence",
            db_ticket.ticket_intelligence,
        )

        db_ticket.knowledge_result = result.get(
            "knowledge_result",
            db_ticket.knowledge_result,
        )

        db_ticket.action_result = result.get(
            "action_result",
            db_ticket.action_result,
        )

        db_ticket.approval_result = result.get(
            "approval_result",
            db_ticket.approval_result,
        )

        db_ticket.escalation_result = result.get(
            "escalation_result",
            db_ticket.escalation_result,
        )

        db_ticket.clarification_result = result.get(
            "clarification_result",
            db_ticket.clarification_result,
        )

        db_ticket.status = _get_ticket_status(result)

        if (
            db_ticket.escalation_result
            and db_ticket.escalation_result.get("escalated")
        ):
            if not db_ticket.escalation_status:
                db_ticket.escalation_status = "OPEN"

        db.commit()
        db.refresh(db_ticket)

        interrupts = result.get("__interrupt__", [])
        interrupt_response = None

        if interrupts:
            interrupt_data = _get_interrupt_value(
                interrupts[0]
            )

            interrupt_response = _get_interrupt_response(
                interrupt_data
            )

        return {
            "message": "Clarification submitted successfully",
            "ticket_id": db_ticket.ticket_id,
            "status": db_ticket.status,
            "description": db_ticket.description,
            "ticket_intelligence": db_ticket.ticket_intelligence,
            "knowledge_result": db_ticket.knowledge_result,
            "action_result": db_ticket.action_result,
            "approval_result": db_ticket.approval_result,
            "escalation_result": db_ticket.escalation_result,
            "clarification_result": db_ticket.clarification_result,
            "interrupt": interrupt_response,
        }

    except HTTPException:
        raise

    except Exception as e:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Clarification processing failed: {str(e)}",
        )


# --------------------------------------------------
# ADMIN APPROVAL / REJECTION
# --------------------------------------------------

@app.post("/tickets/{ticket_id}/approval")
def process_approval(
    ticket_id: str,
    approval_request: ApprovalRequest,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):

    db_ticket = db.query(Ticket).filter(
        Ticket.ticket_id == ticket_id
    ).first()

    if not db_ticket:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found",
        )

    if db_ticket.status != "APPROVAL_PENDING":
        raise HTTPException(
            status_code=409,
            detail="This ticket is not waiting for approval",
        )

    config = build_trace_config(
        ticket_id=ticket_id,
        trigger="admin-approval",
    )

    try:

        snapshot = app.state.support_graph.get_state(config)

        pending_interrupts = _get_pending_interrupts(
            snapshot
        )

        if not pending_interrupts:
            raise HTTPException(
                status_code=409,
                detail="No pending approval request found",
            )

        interrupt_data = pending_interrupts[0]

        if (
            isinstance(interrupt_data, dict)
            and interrupt_data.get("type") == "clarification"
        ):
            raise HTTPException(
                status_code=409,
                detail="This ticket is waiting for clarification, not approval",
            )

        result = app.state.support_graph.invoke(
            Command(
                resume={
                    "decision": approval_request.decision,
                    "approver": current_user.employee_id,
                }
            ),
            config=config,
        )

        db_ticket.approval_result = result.get(
            "approval_result"
        )

        db_ticket.action_result = result.get(
            "action_result",
            db_ticket.action_result,
        )

        db_ticket.escalation_result = result.get(
            "escalation_result",
            db_ticket.escalation_result,
        )

        db_ticket.clarification_result = result.get(
            "clarification_result",
            db_ticket.clarification_result,
        )

        escalation_result = result.get(
            "escalation_result",
            db_ticket.escalation_result,
        )

        if (
            escalation_result
            and escalation_result.get("escalated")
        ):
            db_ticket.status = "ESCALATED"

            if not db_ticket.escalation_status:
                db_ticket.escalation_status = "OPEN"

        elif approval_request.decision == "approve":
            db_ticket.status = "APPROVED"

        else:
            db_ticket.status = "REJECTED"

        db.commit()
        db.refresh(db_ticket)

        return {
            "message": f"Ticket {approval_request.decision} processed successfully",
            "ticket_id": db_ticket.ticket_id,
            "status": db_ticket.status,
            "approval_result": db_ticket.approval_result,
            "action_result": db_ticket.action_result,
            "escalation_result": db_ticket.escalation_result,
        }

    except HTTPException:
        raise

    except Exception as e:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Approval processing failed: {str(e)}",
        )


# --------------------------------------------------
# GET ALL TICKETS
# --------------------------------------------------

@app.get("/tickets")
def get_all_tickets(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    query = db.query(Ticket)

    if current_user.role != "admin":
        query = query.filter(
            Ticket.employee_id == current_user.employee_id
        )

    tickets = query.order_by(
        Ticket.created_at.desc()
    ).all()

    return [
        {
            "ticket_id": ticket.ticket_id,
            "employee_id": ticket.employee_id,
            "subject": ticket.subject,
            "description": ticket.description,
            "status": ticket.status,
            "ticket_intelligence": ticket.ticket_intelligence,
            "knowledge_result": ticket.knowledge_result,
            "action_result": ticket.action_result,
            "approval_result": ticket.approval_result,
            "escalation_result": ticket.escalation_result,
            "clarification_result": ticket.clarification_result,
            "created_at": ticket.created_at,
            "updated_at": ticket.updated_at,
        }
        for ticket in tickets
    ]


# --------------------------------------------------
# GET SINGLE TICKET
# --------------------------------------------------

@app.get("/tickets/{ticket_id}")
def get_ticket(
    ticket_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    db_ticket = db.query(Ticket).filter(
        Ticket.ticket_id == ticket_id
    ).first()

    if not db_ticket:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found",
        )

    if (
        current_user.role != "admin"
        and db_ticket.employee_id != current_user.employee_id
    ):
        raise HTTPException(
            status_code=403,
            detail="You cannot access this ticket",
        )

    config = {
        "configurable": {
            "thread_id": ticket_id
        }
    }

    interrupt_response = None

    try:

        snapshot = app.state.support_graph.get_state(config)

        pending_interrupts = _get_pending_interrupts(
            snapshot
        )

        if pending_interrupts:
            interrupt_response = _get_interrupt_response(
                pending_interrupts[0]
            )

    except Exception:
        interrupt_response = None

    return {
        "ticket_id": db_ticket.ticket_id,
        "employee_id": db_ticket.employee_id,
        "subject": db_ticket.subject,
        "description": db_ticket.description,
        "status": db_ticket.status,
        "ticket_intelligence": db_ticket.ticket_intelligence,
        "knowledge_result": db_ticket.knowledge_result,
        "action_result": db_ticket.action_result,
        "approval_result": db_ticket.approval_result,
        "escalation_result": db_ticket.escalation_result,
        "clarification_result": db_ticket.clarification_result,
        "interrupt": interrupt_response,
        "created_at": db_ticket.created_at,
        "updated_at": db_ticket.updated_at,
    }


# --------------------------------------------------
# CREATE SUPPORT AGENT
# --------------------------------------------------

@app.post("/admin/support-agents")
def create_support_agent(
    request: CreateSupportAgentRequest,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):

    existing_user = db.query(User).filter(
        User.employee_id == request.employee_id
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Employee ID already exists"
        )

    agent = User(
        employee_id=request.employee_id,
        full_name=request.full_name,
        password_hash=hash_password(request.password),
        role="support_agent",
        is_active=True,
    )

    db.add(agent)
    db.commit()
    db.refresh(agent)

    return {
        "message": "Support agent created successfully",
        "agent": {
            "id": agent.id,
            "employee_id": agent.employee_id,
            "full_name": agent.full_name,
            "role": agent.role,
        }
    }


# --------------------------------------------------
# LIST SUPPORT AGENTS
# --------------------------------------------------

@app.get("/admin/support-agents")
def list_support_agents(
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):

    agents = db.query(User).filter(
        User.role == "support_agent",
        User.is_active == True
    ).all()

    return [
        {
            "id": agent.id,
            "employee_id": agent.employee_id,
            "full_name": agent.full_name,
        }
        for agent in agents
    ]


# --------------------------------------------------
# ADMIN ESCALATION QUEUE
# --------------------------------------------------

@app.get("/admin/escalations")
def get_admin_escalations(
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):

    tickets = db.query(Ticket).filter(
        Ticket.status == "ESCALATED"
    ).order_by(
        Ticket.created_at.desc()
    ).all()

    return [
        serialize_escalation(ticket, db)
        for ticket in tickets
    ]


# --------------------------------------------------
# ASSIGN ESCALATION TO SUPPORT AGENT
# --------------------------------------------------

@app.post("/admin/escalations/{ticket_id}/assign")
def assign_escalation(
    ticket_id: str,
    request: AssignEscalationRequest,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):

    ticket = db.query(Ticket).filter(
        Ticket.ticket_id == ticket_id,
        Ticket.status == "ESCALATED"
    ).first()

    if not ticket:
        raise HTTPException(
            status_code=404,
            detail="Escalated ticket not found"
        )

    agent = db.query(User).filter(
        User.id == request.agent_id,
        User.role == "support_agent",
        User.is_active == True
    ).first()

    if not agent:
        raise HTTPException(
            status_code=404,
            detail="Active support agent not found"
        )

    if ticket.escalation_status == "RESOLVED":
        raise HTTPException(
            status_code=409,
            detail="Resolved escalations cannot be reassigned"
        )

    ticket.assigned_agent_id = agent.id
    ticket.escalation_status = "OPEN"
    ticket.assigned_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(ticket)

    return {
        "message": "Escalation assigned successfully",
        "escalation": serialize_escalation(ticket, db)
    }


# --------------------------------------------------
# SUPPORT AGENT ESCALATION QUEUE
# --------------------------------------------------

@app.get("/agent/escalations")
def get_agent_escalations(
    current_user: User = Depends(require_support_agent),
    db: Session = Depends(get_db),
):

    tickets = db.query(Ticket).filter(
        Ticket.assigned_agent_id == current_user.id,
        Ticket.status == "ESCALATED"
    ).order_by(
        Ticket.created_at.desc()
    ).all()

    return [
        serialize_escalation(ticket, db)
        for ticket in tickets
    ]


# --------------------------------------------------
# UPDATE ESCALATION
# --------------------------------------------------

@app.patch("/escalations/{ticket_id}")
def update_escalation(
    ticket_id: str,
    request: UpdateEscalationRequest,
    current_user: User = Depends(require_admin_or_support_agent),
    db: Session = Depends(get_db),
):

    ticket = db.query(Ticket).filter(
        Ticket.ticket_id == ticket_id,
        Ticket.status == "ESCALATED"
    ).first()

    if not ticket:
        raise HTTPException(
            status_code=404,
            detail="Escalated ticket not found"
        )

    # Support agents can only update their own assignments.
    if (
        current_user.role == "support_agent"
        and ticket.assigned_agent_id != current_user.id
    ):
        raise HTTPException(
            status_code=403,
            detail="This escalation is not assigned to you"
        )

    if not ticket.assigned_agent_id:
        raise HTTPException(
            status_code=409,
            detail="This escalation has not been assigned"
        )

    if ticket.escalation_status == "RESOLVED":
        raise HTTPException(
            status_code=409,
            detail="This escalation is already resolved"
        )

    if request.status == "RESOLVED":

        if (
            not request.resolution_notes
            or not request.resolution_notes.strip()
        ):
            raise HTTPException(
                status_code=422,
                detail="Resolution notes are required"
            )

        ticket.resolved_at = datetime.now(timezone.utc)

    ticket.escalation_status = request.status

    if request.resolution_notes is not None:
        ticket.resolution_notes = request.resolution_notes.strip()

    db.commit()
    db.refresh(ticket)

    return {
        "message": "Escalation updated successfully",
        "escalation": serialize_escalation(ticket, db)
    }
