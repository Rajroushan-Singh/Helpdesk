
import sqlite3

import pytest

from langgraph.checkpoint.sqlite import SqliteSaver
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
                "level": "Medium"
            },
            "extracted_information": {
                "issue_summary": description,
                "affected_system": "Company IT System",
                "requested_action": "Reset password",
                "urgency_indicators": [],
                "business_impact": "Individual employee affected"
            }
        }


class FakeRAGPipeline:

    def __init__(self):
        pass

    def answer_question(self, question):

        return {
            "answer": "Follow the password reset policy.",
            "sources": ["POL014"],
            "status": "ANSWERED"
        }


# --------------------------------------------------
# TEST GRAPH FIXTURE
# --------------------------------------------------

@pytest.fixture
def sqlite_graph(tmp_path, monkeypatch):

    monkeypatch.setattr(
        support_graph_module,
        "TicketIntelligenceEngine",
        FakeTicketIntelligenceEngine
    )

    monkeypatch.setattr(
        support_graph_module,
        "HelpDeskRAGPipeline",
        FakeRAGPipeline
    )

    monkeypatch.setattr(
        support_graph_module,
        "execute_action",
        lambda **kwargs: {
            "tool": "request_password_reset",
            "request_id": "REQ_TEST_001",
            "employee_id": kwargs.get("employee_id"),
            "status": "PENDING_APPROVAL"
        }
    )

    database_path = tmp_path / "workflow_reliability.sqlite"

    connection = sqlite3.connect(
        str(database_path),
        check_same_thread=False
    )

    checkpointer = SqliteSaver(connection)
    checkpointer.setup()

    graph = support_graph_module.create_support_graph(
        checkpointer=checkpointer
    )

    yield graph

    connection.close()


# --------------------------------------------------
# HELPER
# --------------------------------------------------

def make_ticket(employee_id, description):

    return {
        "subject": "Password reset request",
        "description": description,
        "employee_id": employee_id
    }


def is_interrupted(snapshot):

    return any(
        task.interrupts
        for task in snapshot.tasks
    )


# --------------------------------------------------
# TEST 1: MULTIPLE TICKET ISOLATION
# --------------------------------------------------

def test_multiple_tickets_have_independent_workflows(sqlite_graph):

    graph = sqlite_graph

    ticket_a_config = {
        "configurable": {
            "thread_id": "ticket-isolation-A"
        }
    }

    ticket_b_config = {
        "configurable": {
            "thread_id": "ticket-isolation-B"
        }
    }

    # Start both tickets.

    result_a = graph.invoke(
        make_ticket(
            "EMP001",
            "I need a password reset."
        ),
        config=ticket_a_config
    )

    result_b = graph.invoke(
        make_ticket(
            "EMP002",
            "I need a password reset."
        ),
        config=ticket_b_config
    )

    assert "__interrupt__" in result_a
    assert "__interrupt__" in result_b

    # Both workflows must be waiting for approval.

    snapshot_a = graph.get_state(ticket_a_config)
    snapshot_b = graph.get_state(ticket_b_config)

    assert is_interrupted(snapshot_a)
    assert is_interrupted(snapshot_b)

    # Approve only ticket A.

    graph.invoke(
        Command(
            resume={
                "decision": "approve",
                "approver": "ADMIN001"
            }
        ),
        config=ticket_a_config
    )

    # Ticket A should be completed.

    snapshot_a = graph.get_state(ticket_a_config)

    assert snapshot_a.values["approval_result"]["status"] == "APPROVED"
    assert snapshot_a.next == ()

    # Ticket B must still be waiting for approval.

    snapshot_b = graph.get_state(ticket_b_config)

    assert is_interrupted(snapshot_b)
    assert snapshot_b.values["employee_id"] == "EMP002"
    assert snapshot_b.values["action_result"]["status"] == "PENDING_APPROVAL"

    # Reject ticket B independently.

    graph.invoke(
        Command(
            resume={
                "decision": "reject",
                "approver": "ADMIN001"
            }
        ),
        config=ticket_b_config
    )

    snapshot_b = graph.get_state(ticket_b_config)

    assert snapshot_b.values["approval_result"]["status"] == "REJECTED"
    assert snapshot_b.next == ()


# --------------------------------------------------
# TEST 2: INVALID APPROVAL DECISION
# --------------------------------------------------

def test_invalid_approval_decision_is_rejected(sqlite_graph):

    config = {
        "configurable": {
            "thread_id": "invalid-approval-ticket"
        }
    }

    result = sqlite_graph.invoke(
        make_ticket(
            "EMP001",
            "I need a password reset."
        ),
        config=config
    )

    assert "__interrupt__" in result

    with pytest.raises(ValueError):

        sqlite_graph.invoke(
            Command(
                resume={
                    "decision": "maybe",
                    "approver": "ADMIN001"
                }
            ),
            config=config
        )


# --------------------------------------------------
# TEST 3: EMPTY CLARIFICATION RESPONSE
# --------------------------------------------------

def test_empty_clarification_response_is_rejected(sqlite_graph):

    config = {
        "configurable": {
            "thread_id": "empty-clarification-ticket"
        }
    }

    result = sqlite_graph.invoke(
        make_ticket(
            "EMP001",
            "My account is not working."
        ),
        config=config
    )

    assert "__interrupt__" in result

    with pytest.raises(ValueError):

        sqlite_graph.invoke(
            Command(
                resume={
                    "response": "   "
                }
            ),
            config=config
        )
