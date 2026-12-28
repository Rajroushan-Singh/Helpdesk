
import pytest

from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

import src.helpdesk.graphs.support_graph as support_graph_module


# --------------------------------------------------
# MOCK AI COMPONENTS
# --------------------------------------------------

class FakeTicketIntelligenceEngine:

    def __init__(self, model_path=None):
        pass

    def process_ticket(self, subject, description):

        return {
            "category": "Technical Support",
            "priority": {
                "priority": "P3",
                "level": "Medium",
            },
            "extracted_information": {
                "issue_summary": description,
                "affected_system": "Company IT System",
                "requested_action": "No action required",
                "urgency_indicators": [],
                "business_impact": "Individual employee affected",
            },
        }


class FakeRAGPipeline:

    def __init__(self):
        pass

    def answer_question(self, question):

        return {
            "answer": "This is a mock policy-grounded answer.",
            "sources": ["POL001"],
        }


# --------------------------------------------------
# TEST FIXTURE
# --------------------------------------------------

@pytest.fixture
def compiled_graph(monkeypatch):

    # Replace expensive AI components.
    monkeypatch.setattr(
        support_graph_module,
        "TicketIntelligenceEngine",
        FakeTicketIntelligenceEngine,
    )

    monkeypatch.setattr(
        support_graph_module,
        "HelpDeskRAGPipeline",
        FakeRAGPipeline,
    )

    # Use an in-memory checkpointer.
    checkpointer = MemorySaver()

    graph = support_graph_module.create_support_graph(
        checkpointer=checkpointer
    )

    return graph


# --------------------------------------------------
# HELPER: INITIAL TICKET STATE
# --------------------------------------------------

def make_ticket(
    subject="Printer issue",
    description="My office printer is not working.",
    employee_id="EMP001",
):

    return {
        "subject": subject,
        "description": description,
        "employee_id": employee_id,
    }


# --------------------------------------------------
# TEST 1: NORMAL TICKET COMPLETION
# --------------------------------------------------

def test_normal_ticket_completes(
    compiled_graph,
    monkeypatch,
):

    # No sensitive operation is required.
    monkeypatch.setattr(
        support_graph_module,
        "execute_action",
        lambda **kwargs: {
            "action": "none",
            "status": "NO_ACTION",
            "message": "No action required.",
        },
    )

    config = {
        "configurable": {
            "thread_id": "normal-ticket-001"
        }
    }

    result = compiled_graph.invoke(
        make_ticket(),
        config=config,
    )

    assert result["ticket_intelligence"] is not None
    assert result["knowledge_result"] is not None

    assert result["action_result"]["status"] == "NO_ACTION"

    assert result.get("approval_result") is None
    assert result.get("__interrupt__") is None


# --------------------------------------------------
# TEST 2: PASSWORD RESET REQUIRES APPROVAL
# --------------------------------------------------

def test_password_reset_requires_approval(
    compiled_graph,
    monkeypatch,
):

    monkeypatch.setattr(
        support_graph_module,
        "execute_action",
        lambda **kwargs: {
            "tool": "request_password_reset",
            "request_id": "REQ001",
            "employee_id": "EMP001",
            "status": "PENDING_APPROVAL",
        },
    )

    config = {
        "configurable": {
            "thread_id": "approval-ticket-001"
        }
    }

    result = compiled_graph.invoke(
        make_ticket(
            subject="Password reset",
            description="I need a password reset.",
        ),
        config=config,
    )

    # Graph should pause at the approval node.
    assert "__interrupt__" in result

    assert result["action_result"]["status"] == "PENDING_APPROVAL"

    assert result.get("approval_result") is None


# --------------------------------------------------
# TEST 3: ADMIN APPROVES PASSWORD RESET
# --------------------------------------------------

def test_admin_approval_resumes_workflow(
    compiled_graph,
    monkeypatch,
):

    monkeypatch.setattr(
        support_graph_module,
        "execute_action",
        lambda **kwargs: {
            "tool": "request_password_reset",
            "request_id": "REQ002",
            "employee_id": "EMP001",
            "status": "PENDING_APPROVAL",
        },
    )

    config = {
        "configurable": {
            "thread_id": "approval-ticket-002"
        }
    }

    # First execution pauses for approval.
    compiled_graph.invoke(
        make_ticket(
            subject="Password reset",
            description="I need a password reset.",
        ),
        config=config,
    )

    # Resume after administrator approval.
    result = compiled_graph.invoke(
        Command(
            resume={
                "decision": "approve",
                "approver": "ADMIN001",
            }
        ),
        config=config,
    )

    assert result["approval_result"]["decision"] == "approve"

    assert result["approval_result"]["status"] == "APPROVED"

    assert result["approval_result"]["approver"] == "ADMIN001"

    # Workflow must continue to the escalation node.
    assert "escalation_result" in result


# --------------------------------------------------
# TEST 4: ADMIN REJECTS PASSWORD RESET
# --------------------------------------------------

def test_admin_rejection_resumes_workflow(
    compiled_graph,
    monkeypatch,
):

    monkeypatch.setattr(
        support_graph_module,
        "execute_action",
        lambda **kwargs: {
            "tool": "request_password_reset",
            "request_id": "REQ003",
            "employee_id": "EMP001",
            "status": "PENDING_APPROVAL",
        },
    )

    config = {
        "configurable": {
            "thread_id": "approval-ticket-003"
        }
    }

    compiled_graph.invoke(
        make_ticket(
            subject="Password reset",
            description="I need a password reset.",
        ),
        config=config,
    )

    result = compiled_graph.invoke(
        Command(
            resume={
                "decision": "reject",
                "approver": "ADMIN001",
            }
        ),
        config=config,
    )

    assert result["approval_result"]["decision"] == "reject"

    assert result["approval_result"]["status"] == "REJECTED"

    assert result["approval_result"]["approver"] == "ADMIN001"


# --------------------------------------------------
# TEST 5: SECURITY INCIDENT ESCALATION
# --------------------------------------------------

def test_security_incident_escalates(
    compiled_graph,
    monkeypatch,
):

    monkeypatch.setattr(
        support_graph_module,
        "execute_action",
        lambda **kwargs: {
            "action": "none",
            "status": "NO_ACTION",
            "message": "No automated action available.",
        },
    )

    config = {
        "configurable": {
            "thread_id": "security-ticket-001"
        }
    }

    result = compiled_graph.invoke(
        make_ticket(
            subject="My account has been hacked",
            description=(
                "I noticed unauthorized access "
                "to my company account."
            ),
        ),
        config=config,
    )

    escalation = result["escalation_result"]

    assert escalation is not None
    assert escalation["escalated"] is True
    assert escalation["status"] == "OPEN"


# --------------------------------------------------
# TEST 6: WORKFLOW STATE PERSISTENCE
# --------------------------------------------------

def test_workflow_state_persists_after_approval(
    compiled_graph,
    monkeypatch,
):

    monkeypatch.setattr(
        support_graph_module,
        "execute_action",
        lambda **kwargs: {
            "tool": "request_password_reset",
            "request_id": "REQ004",
            "employee_id": "EMP001",
            "status": "PENDING_APPROVAL",
        },
    )

    config = {
        "configurable": {
            "thread_id": "persistent-ticket-001"
        }
    }

    # Start workflow.
    compiled_graph.invoke(
        make_ticket(
            subject="Password reset",
            description="I need a password reset.",
        ),
        config=config,
    )

    # Verify state is saved while waiting for approval.
    paused_snapshot = compiled_graph.get_state(config)

    assert paused_snapshot.values["action_result"]["status"] == (
        "PENDING_APPROVAL"
    )

    assert len(paused_snapshot.tasks) > 0

    # Resume workflow.
    compiled_graph.invoke(
        Command(
            resume={
                "decision": "approve",
                "approver": "ADMIN001",
            }
        ),
        config=config,
    )

    # Verify completed workflow state is persisted.
    final_snapshot = compiled_graph.get_state(config)

    assert final_snapshot.values["approval_result"]["status"] == (
        "APPROVED"
    )

    assert final_snapshot.values["escalation_result"] is None
