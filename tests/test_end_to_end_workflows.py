
from unittest.mock import MagicMock

import pytest
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

import src.helpdesk.graphs.support_graph as support_graph_module


# ==================================================
# TEST GRAPH FACTORY
# ==================================================

def build_graph(
    monkeypatch,
    action_result=None,
    rag_result=None,
    requested_action="No action required",
):
    """Build the real support graph with mocked AI components."""

    intelligence = MagicMock()
    rag = MagicMock()
    action = MagicMock()

    intelligence.process_ticket.return_value = {
        "category": "Technical Support",
        "priority": {
            "priority": "P3",
            "level": "Medium",
        },
        "extracted_information": {
            "issue_summary": "Employee reported an IT issue.",
            "affected_system": "Company IT System",
            "requested_action": requested_action,
            "urgency_indicators": [],
            "business_impact": "Individual employee affected",
        },
    }

    rag.answer_question.return_value = rag_result or {
        "answer": "Mock policy-grounded answer.",
        "sources": ["POL001"],
        "status": "ANSWERED",
    }

    action.return_value = action_result or {
        "action": "none",
        "status": "NO_ACTION",
        "message": "No action required.",
    }

    monkeypatch.setattr(
        support_graph_module,
        "TicketIntelligenceEngine",
        lambda model_path=None: intelligence,
    )

    monkeypatch.setattr(
        support_graph_module,
        "HelpDeskRAGPipeline",
        lambda: rag,
    )

    monkeypatch.setattr(
        support_graph_module,
        "execute_action",
        action,
    )

    graph = support_graph_module.create_support_graph(
        checkpointer=MemorySaver()
    )

    return graph, intelligence, rag, action


def make_config(thread_id):
    return {
        "configurable": {
            "thread_id": thread_id,
        }
    }


def make_ticket(
    subject="Printer issue",
    description="My office printer is not working.",
):
    return {
        "subject": subject,
        "description": description,
        "employee_id": "EMP001",
    }


# ==================================================
# TEST 1: NORMAL END-TO-END WORKFLOW
# ==================================================

def test_normal_ticket_full_workflow(monkeypatch):

    graph, intelligence, rag, action = build_graph(
        monkeypatch
    )

    result = graph.invoke(
        make_ticket(),
        config=make_config("e2e-normal-001"),
    )

    assert result["ticket_intelligence"] is not None
    assert result["knowledge_result"] is not None

    assert result["action_result"]["status"] == "NO_ACTION"

    assert result["escalation_result"] is None

    assert result.get("__interrupt__") is None

    intelligence.process_ticket.assert_called_once()
    rag.answer_question.assert_called_once()
    action.assert_called_once()


# ==================================================
# TEST 2: CLARIFICATION PAUSE AND RESUME
# ==================================================

def test_clarification_full_workflow(monkeypatch):

    graph, intelligence, rag, action = build_graph(
        monkeypatch
    )

    config = make_config("e2e-clarification-001")

    initial_result = graph.invoke(
        make_ticket(
            subject="Account issue",
            description="My account is not working.",
        ),
        config=config,
    )

    interrupts = initial_result.get("__interrupt__", [])

    assert len(interrupts) == 1

    assert interrupts[0].value["type"] == "clarification"

    assert interrupts[0].value["status"] == (
        "WAITING_FOR_INFORMATION"
    )

    # Downstream agents must not execute before clarification.
    rag.answer_question.assert_not_called()
    action.assert_not_called()

    response = (
        "I cannot log in to my company account. "
        "It displays an invalid credentials error."
    )

    resumed_result = graph.invoke(
        Command(
            resume={
                "response": response,
            }
        ),
        config=config,
    )

    assert (
        resumed_result["clarification_result"]["status"]
        == "ANSWERED"
    )

    assert response in resumed_result["description"]

    # Verify the remaining workflow executed.
    rag.answer_question.assert_called_once()
    action.assert_called_once()

    # Intake must not execute again during resume.
    intelligence.process_ticket.assert_called_once()

    assert not resumed_result.get("__interrupt__", [])


# ==================================================
# TEST 3: ADMIN APPROVAL PAUSE AND RESUME
# ==================================================

def test_approval_full_workflow(monkeypatch):

    graph, intelligence, rag, action = build_graph(
        monkeypatch,
        action_result={
            "tool": "request_password_reset",
            "request_id": "REQ-E2E-001",
            "employee_id": "EMP001",
            "status": "PENDING_APPROVAL",
        },
        requested_action="Reset employee password",
    )

    config = make_config("e2e-approval-001")

    initial_result = graph.invoke(
        make_ticket(
            subject="Password reset",
            description="I need a password reset.",
        ),
        config=config,
    )

    interrupts = initial_result.get("__interrupt__", [])

    assert len(interrupts) == 1

    assert initial_result["action_result"]["status"] == (
        "PENDING_APPROVAL"
    )

    assert initial_result.get("approval_result") is None

    # Resume after administrator approval.
    resumed_result = graph.invoke(
        Command(
            resume={
                "decision": "approve",
                "approver": "ADMIN001",
            }
        ),
        config=config,
    )

    assert resumed_result["approval_result"]["status"] == (
        "APPROVED"
    )

    assert resumed_result["approval_result"]["approver"] == (
        "ADMIN001"
    )

    assert resumed_result["escalation_result"] is None

    intelligence.process_ticket.assert_called_once()
    rag.answer_question.assert_called_once()
    action.assert_called_once()


# ==================================================
# TEST 4: SECURITY INCIDENT ESCALATION
# ==================================================

def test_security_incident_full_workflow(monkeypatch):

    graph, intelligence, rag, action = build_graph(
        monkeypatch
    )

    result = graph.invoke(
        make_ticket(
            subject="My account has been hacked",
            description=(
                "I noticed unauthorized access "
                "to my company account."
            ),
        ),
        config=make_config("e2e-security-001"),
    )

    assert result.get("clarification_result") is None

    escalation = result["escalation_result"]

    assert escalation is not None
    assert escalation["escalated"] is True
    assert escalation["status"] == "OPEN"

    # Security incidents must not be blocked by clarification.
    rag.answer_question.assert_called_once()
    action.assert_called_once()


# ==================================================
# TEST 5: UNSUPPORTED ACTION ESCALATION
# ==================================================

def test_unsupported_action_escalates(monkeypatch):

    graph, intelligence, rag, action = build_graph(
        monkeypatch,
        action_result={
            "action": "install_software",
            "status": "UNSUPPORTED",
            "message": "This action is not supported.",
        },
        requested_action="Install an unapproved application",
    )

    result = graph.invoke(
        make_ticket(
            subject="Software installation",
            description=(
                "I need an application installed "
                "on my company laptop."
            ),
        ),
        config=make_config("e2e-unsupported-001"),
    )

    escalation = result["escalation_result"]

    assert escalation is not None
    assert escalation["escalated"] is True
    assert escalation["status"] == "OPEN"

    assert "action_status" in escalation

    action.assert_called_once()


# ==================================================
# TEST 6: RAG INSUFFICIENT-EVIDENCE ABSTENTION
# ==================================================

def test_rag_abstention_is_preserved(monkeypatch):

    graph, intelligence, rag, action = build_graph(
        monkeypatch,
        rag_result={
            "answer": (
                "I could not find sufficient information "
                "in the available IT policies."
            ),
            "sources": [],
            "status": "INSUFFICIENT_EVIDENCE",
        },
    )

    result = graph.invoke(
        make_ticket(
            subject="Company vacation policy",
            description=(
                "How many paid vacation days "
                "does the company provide?"
            ),
        ),
        config=make_config("e2e-rag-abstention-001"),
    )

    knowledge = result["knowledge_result"]

    assert knowledge["status"] == "INSUFFICIENT_EVIDENCE"
    assert knowledge["sources"] == []
    assert "could not find sufficient information" in (
        knowledge["answer"].lower()
    )

    # Current graph continues to the Action Agent after RAG.
    action.assert_called_once()

    assert result["action_result"]["status"] == "NO_ACTION"


# ==================================================
# TEST 7: WORKFLOW STATE PERSISTENCE
# ==================================================

def test_completed_workflow_state_is_persisted(monkeypatch):

    graph, intelligence, rag, action = build_graph(
        monkeypatch
    )

    config = make_config("e2e-persistence-001")

    graph.invoke(
        make_ticket(),
        config=config,
    )

    snapshot = graph.get_state(config)

    assert snapshot.values["ticket_intelligence"] is not None
    assert snapshot.values["knowledge_result"] is not None

    assert snapshot.values["action_result"]["status"] == (
        "NO_ACTION"
    )

    assert snapshot.values["escalation_result"] is None
    assert snapshot.next == ()
