
import pytest

from types import SimpleNamespace
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from fastapi.testclient import TestClient

from src.helpdesk.api import main
from src.helpdesk.api import auth_dependencies
from src.helpdesk.api import auth_routes

from src.helpdesk.api.database import Base
from src.helpdesk.api.user_model import User
from src.helpdesk.api.models import Ticket


# --------------------------------------------------
# MOCK LANGGRAPH WORKFLOW
# --------------------------------------------------

class FakeSupportGraph:

    def invoke(self, state, config=None):

        return {
            "ticket_intelligence": {
                "category": "Technical Support",
                "priority": {
                    "priority": "P3",
                    "level": "Medium",
                },
                "extracted_information": {
                    "issue_summary": "Test issue",
                },
            },
            "knowledge_result": {
                "answer": "This is a test policy answer.",
                "sources": [],
            },
            "action_result": {
                "status": "NO_ACTION",
            },
            "approval_result": None,
            "escalation_result": None,
        }


# --------------------------------------------------
# TEST FIXTURE
# --------------------------------------------------
@pytest.fixture
def api_client(monkeypatch):

    # --------------------------------------------------
    # CREATE ISOLATED IN-MEMORY DATABASE
    # --------------------------------------------------

    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine,
    )

    # Expose test session factory to persistence tests.
    main.app.state.TestingSessionLocal = TestingSessionLocal

    Base.metadata.create_all(bind=test_engine)

    # --------------------------------------------------
    # DATABASE DEPENDENCY OVERRIDE
    # --------------------------------------------------

    def override_get_db():

        db = TestingSessionLocal()

        try:
            yield db
        finally:
            db.close()

    main.app.dependency_overrides[
        main.get_db
    ] = override_get_db

    main.app.dependency_overrides[
        auth_dependencies.get_db
    ] = override_get_db

    # --------------------------------------------------
    # SEED TEST USERS
    # --------------------------------------------------

    db = TestingSessionLocal()

    employee = User(
        employee_id="EMP_TEST",
        full_name="Test Employee",
        password_hash="test-hash",
        role="employee",
        is_active=True,
    )

    another_employee = User(
        employee_id="EMP_OTHER",
        full_name="Another Employee",
        password_hash="test-hash",
        role="employee",
        is_active=True,
    )

    admin = User(
        employee_id="ADMIN_TEST",
        full_name="Test Administrator",
        password_hash="test-hash",
        role="admin",
        is_active=True,
    )

    db.add_all([
        employee,
        another_employee,
        admin,
    ])

    db.commit()
    db.close()

    # --------------------------------------------------
    # MOCK PASSWORD VERIFICATION
    # --------------------------------------------------

    monkeypatch.setattr(
        auth_routes,
        "verify_password",
        lambda password, hashed: (
            password == "TestPassword123!"
            and hashed == "test-hash"
        ),
    )

    # --------------------------------------------------
    # INJECT MOCK LANGGRAPH WORKFLOW
    # --------------------------------------------------

    previous_graph = getattr(
        main.app.state,
        "support_graph",
        None,
    )

    main.app.state.support_graph = FakeSupportGraph()

    # Avoid triggering real application lifespan.
    client = TestClient(main.app)

    yield client

    # --------------------------------------------------
    # CLEANUP
    # --------------------------------------------------

    client.close()

    main.app.dependency_overrides.clear()

    # Restore previous graph.
    if previous_graph is not None:
        main.app.state.support_graph = previous_graph

    elif hasattr(main.app.state, "support_graph"):
        del main.app.state.support_graph

    # Remove test session factory.
    if hasattr(main.app.state, "TestingSessionLocal"):
        del main.app.state.TestingSessionLocal

    # Drop test database tables.
    Base.metadata.drop_all(bind=test_engine)

    test_engine.dispose()
# --------------------------------------------------
# HELPER: LOGIN
# --------------------------------------------------

def get_token(client, employee_id, password="TestPassword123!"):

    response = client.post(
        "/auth/login",
        json={
            "employee_id": employee_id,
            "password": password,
        },
    )

    assert response.status_code == 200

    return response.json()["access_token"]


# --------------------------------------------------
# TEST 1: HEALTH CHECK
# --------------------------------------------------

def test_health_check(api_client):

    response = api_client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


# --------------------------------------------------
# TEST 2: SUCCESSFUL LOGIN
# --------------------------------------------------

def test_employee_login(api_client):

    response = api_client.post(
        "/auth/login",
        json={
            "employee_id": "EMP_TEST",
            "password": "TestPassword123!",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["user"]["role"] == "employee"


# --------------------------------------------------
# TEST 3: INVALID LOGIN
# --------------------------------------------------

def test_invalid_login(api_client):

    response = api_client.post(
        "/auth/login",
        json={
            "employee_id": "EMP_TEST",
            "password": "WrongPassword",
        },
    )

    assert response.status_code == 401


# --------------------------------------------------
# TEST 4: UNAUTHENTICATED ACCESS
# --------------------------------------------------

def test_unauthenticated_ticket_access(api_client):

    response = api_client.get("/tickets")

    assert response.status_code == 401


# --------------------------------------------------
# TEST 5: GET CURRENT USER PROFILE
# --------------------------------------------------

def test_get_employee_profile(api_client):

    token = get_token(
        api_client,
        "EMP_TEST",
    )

    response = api_client.get(
        "/auth/me",
        headers={
            "Authorization": f"Bearer {token}"
        },
    )

    assert response.status_code == 200
    assert response.json()["employee_id"] == "EMP_TEST"
    assert response.json()["role"] == "employee"


# --------------------------------------------------
# TEST 6: CREATE TICKET
# --------------------------------------------------

def test_create_ticket(api_client):

    token = get_token(
        api_client,
        "EMP_TEST",
    )

    response = api_client.post(
        "/tickets",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "subject": "Test printer issue",
            "description": "My office printer is not working.",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["ticket_id"] is not None
    assert data["employee_id"] == "EMP_TEST"
    assert data["status"] == "COMPLETED"
    assert data["ticket_intelligence"] is not None


# --------------------------------------------------
# TEST 7: EMPLOYEE CAN ONLY VIEW OWN TICKETS
# --------------------------------------------------

def test_employee_cannot_access_another_employee_ticket(
    api_client,
):

    # Create a ticket as the first employee.
    employee_token = get_token(
        api_client,
        "EMP_TEST",
    )

    create_response = api_client.post(
        "/tickets",
        headers={
            "Authorization": f"Bearer {employee_token}"
        },
        json={
            "subject": "Private employee ticket",
            "description": "This ticket belongs to another employee.",
        },
    )

    ticket_id = create_response.json()["ticket_id"]

    # Try accessing it as another employee.
    other_token = get_token(
        api_client,
        "EMP_OTHER",
    )

    response = api_client.get(
        f"/tickets/{ticket_id}",
        headers={
            "Authorization": f"Bearer {other_token}"
        },
    )

    assert response.status_code == 403


# --------------------------------------------------
# TEST 8: EMPLOYEE CANNOT APPROVE TICKETS
# --------------------------------------------------

def test_employee_cannot_approve_ticket(api_client):

    token = get_token(
        api_client,
        "EMP_TEST",
    )

    response = api_client.post(
        "/tickets/some-ticket-id/approval",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "decision": "approve",
        },
    )

    assert response.status_code == 403




# --------------------------------------------------
# APPROVAL WORKFLOW INTEGRATION TESTS
# --------------------------------------------------

from types import SimpleNamespace


class FakeApprovalGraph:
    """
    Simulates a LangGraph workflow that pauses for admin approval
    and resumes after an approval decision.
    """

    def __init__(self, escalate_after_approval=False):
        self.escalate_after_approval = escalate_after_approval

    def invoke(self, state, config=None):

        # Initial ticket submission.
        if isinstance(state, dict):

            return {
                "ticket_intelligence": {
                    "priority": {
                        "priority": "P3",
                        "level": "Medium",
                    },
                    "extracted_information": {
                        "issue_summary": "Password reset request",
                        "requested_action": "Reset password",
                    },
                },
                "knowledge_result": {
                    "answer": "Follow the password reset policy."
                },
                "action_result": {
                    "status": "PENDING_APPROVAL",
                    "action": "request_password_reset",
                },
                "approval_result": None,
                "escalation_result": None,
                "__interrupt__": [
                    {
                        "action": "request_password_reset",
                        "message": "Administrator approval required.",
                    }
                ],
            }

        # Resuming the workflow after admin decision.
        decision = state.resume["decision"]

        if decision == "approve":

            approval_result = {
                "status": "APPROVED",
                "decision": "approve",
            }

            action_result = {
                "status": "APPROVED",
            }

            if self.escalate_after_approval:

                escalation_result = {
                    "escalated": True,
                    "status": "OPEN",
                    "escalation_reasons": [
                        "High-priority ticket requires human attention."
                    ],
                    "handoff_summary": "Human support required.",
                }

            else:
                escalation_result = None

        else:

            approval_result = {
                "status": "REJECTED",
                "decision": "reject",
            }

            action_result = {
                "status": "REJECTED",
            }

            escalation_result = None

        return {
            "approval_result": approval_result,
            "action_result": action_result,
            "escalation_result": escalation_result,
        }

    def get_state(self, config):

        # Simulate a pending LangGraph interrupt.
        pending_interrupt = SimpleNamespace(
            value={
                "action": "request_password_reset",
                "message": "Administrator approval required.",
            }
        )

        task = SimpleNamespace(
            interrupts=[pending_interrupt]
        )

        return SimpleNamespace(
            values={"subject": "Password reset request"},
            tasks=[task],
        )


# --------------------------------------------------
# HELPER: CREATE APPROVAL-PENDING TICKET
# --------------------------------------------------

def create_approval_pending_ticket(client):

    employee_token = get_token(
        client,
        "EMP_TEST",
    )

    response = client.post(
        "/tickets",
        headers={
            "Authorization": f"Bearer {employee_token}"
        },
        json={
            "subject": "Password reset request",
            "description": "I need a password reset for my account.",
        },
    )

    assert response.status_code == 200, response.text

    assert response.json()["status"] == "APPROVAL_PENDING"

    return response.json()["ticket_id"]


# --------------------------------------------------
# TEST 9: ADMIN APPROVES A TICKET
# --------------------------------------------------

def test_admin_approves_ticket(api_client):

    api_client.app.state.support_graph = FakeApprovalGraph(
        escalate_after_approval=False
    )

    ticket_id = create_approval_pending_ticket(api_client)

    admin_token = get_token(
        api_client,
        "ADMIN_TEST",
    )

    response = api_client.post(
        f"/tickets/{ticket_id}/approval",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "decision": "approve",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "APPROVED"
    assert data["approval_result"]["decision"] == "approve"

    # Verify that the database contains the updated status.
    ticket_response = api_client.get(
        f"/tickets/{ticket_id}",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
    )

    assert ticket_response.status_code == 200
    assert ticket_response.json()["status"] == "APPROVED"


# --------------------------------------------------
# TEST 10: ADMIN REJECTS A TICKET
# --------------------------------------------------

def test_admin_rejects_ticket(api_client):

    api_client.app.state.support_graph = FakeApprovalGraph()

    ticket_id = create_approval_pending_ticket(api_client)

    admin_token = get_token(
        api_client,
        "ADMIN_TEST",
    )

    response = api_client.post(
        f"/tickets/{ticket_id}/approval",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "decision": "reject",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "REJECTED"
    assert data["approval_result"]["decision"] == "reject"

    # Verify persisted rejection.
    ticket_response = api_client.get(
        f"/tickets/{ticket_id}",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
    )

    assert ticket_response.status_code == 200
    assert ticket_response.json()["status"] == "REJECTED"


# --------------------------------------------------
# TEST 11: APPROVED TICKET GETS ESCALATED
# --------------------------------------------------

def test_approved_ticket_can_be_escalated(api_client):

    api_client.app.state.support_graph = FakeApprovalGraph(
        escalate_after_approval=True
    )

    ticket_id = create_approval_pending_ticket(api_client)

    admin_token = get_token(
        api_client,
        "ADMIN_TEST",
    )

    response = api_client.post(
        f"/tickets/{ticket_id}/approval",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "decision": "approve",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "ESCALATED"
    assert data["approval_result"]["status"] == "APPROVED"
    assert data["escalation_result"]["escalated"] is True

    # Verify that escalation was persisted.
    ticket_response = api_client.get(
        f"/tickets/{ticket_id}",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
    )

    assert ticket_response.status_code == 200

    ticket_data = ticket_response.json()

    assert ticket_data["status"] == "ESCALATED"
    assert ticket_data["escalation_result"]["escalated"] is True



# --------------------------------------------------
# DATABASE PERSISTENCE TESTS
# --------------------------------------------------

from datetime import datetime, timezone
from sqlalchemy import select


def get_test_db(api_client):
    """Create an independent session for database verification."""
    return api_client.app.state.TestingSessionLocal()


def create_completed_ticket(api_client):
    """Create a ticket using the employee API."""

    token = get_token(api_client, "EMP_TEST")

    response = api_client.post(
        "/tickets",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "subject": "Database persistence test",
            "description": "My office printer is not working.",
        },
    )

    assert response.status_code == 200, response.text

    return response.json()["ticket_id"]


def test_ticket_and_ai_results_persist_in_database(api_client):

    ticket_id = create_completed_ticket(api_client)

    # Open an independent database session.
    db = get_test_db(api_client)

    try:
        ticket = db.query(Ticket).filter(
            Ticket.ticket_id == ticket_id
        ).first()

        assert ticket is not None
        assert ticket.employee_id == "EMP_TEST"
        assert ticket.subject == "Database persistence test"
        assert ticket.status == "COMPLETED"

        # Verify AI-generated JSON fields.
        assert ticket.ticket_intelligence is not None
        assert ticket.ticket_intelligence["category"] == "Technical Support"

        assert ticket.knowledge_result is not None
        assert ticket.knowledge_result["answer"] == (
            "This is a test policy answer."
        )

        assert ticket.action_result["status"] == "NO_ACTION"

        assert ticket.approval_result is None
        assert ticket.escalation_result is None

        assert ticket.created_at is not None
        assert ticket.updated_at is not None

    finally:
        db.close()


def test_ticket_data_available_in_new_database_session(api_client):

    ticket_id = create_completed_ticket(api_client)

    # First session.
    db1 = get_test_db(api_client)

    ticket1 = db1.query(Ticket).filter(
        Ticket.ticket_id == ticket_id
    ).first()

    assert ticket1 is not None

    expected_subject = ticket1.subject

    db1.close()

    # Completely new session.
    db2 = get_test_db(api_client)

    try:
        ticket2 = db2.query(Ticket).filter(
            Ticket.ticket_id == ticket_id
        ).first()

        assert ticket2 is not None
        assert ticket2.subject == expected_subject
        assert ticket2.status == "COMPLETED"

    finally:
        db2.close()


def test_approval_result_persists_in_database(api_client):

    api_client.app.state.support_graph = FakeApprovalGraph()

    ticket_id = create_approval_pending_ticket(api_client)

    admin_token = get_token(api_client, "ADMIN_TEST")

    response = api_client.post(
        f"/tickets/{ticket_id}/approval",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"decision": "approve"},
    )

    assert response.status_code == 200

    db = get_test_db(api_client)

    try:
        ticket = db.query(Ticket).filter(
            Ticket.ticket_id == ticket_id
        ).first()

        assert ticket is not None
        assert ticket.status == "APPROVED"

        assert ticket.approval_result is not None
        assert ticket.approval_result["decision"] == "approve"
        assert ticket.approval_result["status"] == "APPROVED"

        assert ticket.action_result["status"] == "APPROVED"

    finally:
        db.close()


def test_rejection_result_persists_in_database(api_client):

    api_client.app.state.support_graph = FakeApprovalGraph()

    ticket_id = create_approval_pending_ticket(api_client)

    admin_token = get_token(api_client, "ADMIN_TEST")

    response = api_client.post(
        f"/tickets/{ticket_id}/approval",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"decision": "reject"},
    )

    assert response.status_code == 200

    db = get_test_db(api_client)

    try:
        ticket = db.query(Ticket).filter(
            Ticket.ticket_id == ticket_id
        ).first()

        assert ticket.status == "REJECTED"
        assert ticket.approval_result["decision"] == "reject"
        assert ticket.action_result["status"] == "REJECTED"

    finally:
        db.close()


def test_escalation_result_persists_in_database(api_client):

    api_client.app.state.support_graph = FakeApprovalGraph(
        escalate_after_approval=True
    )

    ticket_id = create_approval_pending_ticket(api_client)

    admin_token = get_token(api_client, "ADMIN_TEST")

    response = api_client.post(
        f"/tickets/{ticket_id}/approval",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"decision": "approve"},
    )

    assert response.status_code == 200

    db = get_test_db(api_client)

    try:
        ticket = db.query(Ticket).filter(
            Ticket.ticket_id == ticket_id
        ).first()

        assert ticket.status == "ESCALATED"
        assert ticket.approval_result["status"] == "APPROVED"
        assert ticket.escalation_result["escalated"] is True
        assert ticket.escalation_result["status"] == "OPEN"

    finally:
        db.close()


def test_updated_at_changes_after_approval(api_client):

    api_client.app.state.support_graph = FakeApprovalGraph()

    ticket_id = create_approval_pending_ticket(api_client)

    # Force an old timestamp so the update is unambiguous.
    db = get_test_db(api_client)

    try:
        ticket = db.query(Ticket).filter(
            Ticket.ticket_id == ticket_id
        ).first()

        ticket.updated_at = datetime(
            2000, 1, 1, tzinfo=timezone.utc
        )

        db.commit()

    finally:
        db.close()

    admin_token = get_token(api_client, "ADMIN_TEST")

    response = api_client.post(
        f"/tickets/{ticket_id}/approval",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"decision": "approve"},
    )

    assert response.status_code == 200

    db = get_test_db(api_client)

    try:
        ticket = db.query(Ticket).filter(
            Ticket.ticket_id == ticket_id
        ).first()

        assert ticket.updated_at.year > 2000

    finally:
        db.close()
