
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
                "level": "Medium",
            },
            "extracted_information": {
                "issue_summary": description,
                "affected_system": "Company IT System",
                "requested_action": "Reset password",
                "urgency_indicators": [],
                "business_impact": "Individual employee affected",
            },
        }


class FakeRAGPipeline:

    def __init__(self):
        pass

    def answer_question(self, question):

        return {
            "answer": "Follow the password reset policy.",
            "sources": ["POL014"],
            "status": "ANSWERED",
        }


# --------------------------------------------------
# HELPER: INITIAL TICKET
# --------------------------------------------------

def make_ticket():

    return {
        "subject": "Password reset request",
        "description": "I need a password reset for my account.",
        "employee_id": "EMP001",
    }


# --------------------------------------------------
# HELPER: CREATE GRAPH WITH SQLITE CHECKPOINTER
# --------------------------------------------------

def create_test_graph(database_path):

    connection = sqlite3.connect(
        str(database_path),
        check_same_thread=False,
    )

    checkpointer = SqliteSaver(connection)

    # Create checkpoint tables if they do not exist.
    checkpointer.setup()

    graph = support_graph_module.create_support_graph(
        checkpointer=checkpointer
    )

    return graph, connection


# --------------------------------------------------
# TEST: CHECKPOINT SURVIVES GRAPH RECREATION
# --------------------------------------------------

def test_workflow_resumes_after_graph_recreation(
    tmp_path,
    monkeypatch,
):

    # --------------------------------------------------
    # MOCK EXPENSIVE AI COMPONENTS
    # --------------------------------------------------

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

    # Mock the IT action tool.
    monkeypatch.setattr(
        support_graph_module,
        "execute_action",
        lambda **kwargs: {
            "tool": "request_password_reset",
            "request_id": "REQ_PERSIST_001",
            "employee_id": "EMP001",
            "status": "PENDING_APPROVAL",
        },
    )

    # --------------------------------------------------
    # CREATE TEMPORARY CHECKPOINT DATABASE
    # --------------------------------------------------

    database_path = tmp_path / "checkpoint_test.sqlite"

    config = {
        "configurable": {
            "thread_id": "persistent-approval-ticket-001",
        }
    }

    connection1 = None
    connection2 = None

    try:

        # ==================================================
        # PHASE 1: START WORKFLOW
        # ==================================================

        graph1, connection1 = create_test_graph(
            database_path
        )

        initial_result = graph1.invoke(
            make_ticket(),
            config=config,
        )

        # Workflow must pause for approval.
        assert "__interrupt__" in initial_result

        assert (
            initial_result["action_result"]["status"]
            == "PENDING_APPROVAL"
        )

        # Verify checkpoint exists.
        paused_snapshot = graph1.get_state(config)

        assert (
            paused_snapshot.values["action_result"]["status"]
            == "PENDING_APPROVAL"
        )

        assert len(paused_snapshot.tasks) > 0

        assert len(paused_snapshot.tasks[0].interrupts) > 0

        # ==================================================
        # PHASE 2: SIMULATE APPLICATION RESTART
        # ==================================================

        # Close the original database connection.
        connection1.close()
        connection1 = None

        # Create a NEW connection and NEW graph instance
        # using the SAME checkpoint database.
        graph2, connection2 = create_test_graph(
            database_path
        )

        # ==================================================
        # PHASE 3: RESTORE PREVIOUS WORKFLOW
        # ==================================================

        restored_snapshot = graph2.get_state(config)

        # Verify that the previous state was recovered.
        assert (
            restored_snapshot.values["subject"]
            == "Password reset request"
        )

        assert (
            restored_snapshot.values["action_result"]["status"]
            == "PENDING_APPROVAL"
        )

        # The approval interrupt must still be pending.
        assert len(restored_snapshot.tasks) > 0

        assert len(restored_snapshot.tasks[0].interrupts) > 0

        # ==================================================
        # PHASE 4: RESUME WORKFLOW
        # ==================================================

        final_result = graph2.invoke(
            Command(
                resume={
                    "decision": "approve",
                    "approver": "ADMIN001",
                }
            ),
            config=config,
        )

        # Verify approval was processed.
        assert (
            final_result["approval_result"]["decision"]
            == "approve"
        )

        assert (
            final_result["approval_result"]["status"]
            == "APPROVED"
        )

        assert (
            final_result["approval_result"]["approver"]
            == "ADMIN001"
        )

        # Workflow should continue to the escalation node.
        assert "escalation_result" in final_result

        # ==================================================
        # PHASE 5: VERIFY FINAL PERSISTED STATE
        # ==================================================

        final_snapshot = graph2.get_state(config)

        assert (
            final_snapshot.values["approval_result"]["status"]
            == "APPROVED"
        )

        assert (
            final_snapshot.values["approval_result"]["approver"]
            == "ADMIN001"
        )

        assert final_snapshot.next == ()

    finally:

        # Close database connections.
        if connection1 is not None:
            connection1.close()

        if connection2 is not None:
            connection2.close()
