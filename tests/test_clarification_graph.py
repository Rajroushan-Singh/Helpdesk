
from unittest.mock import MagicMock, patch

from langgraph.checkpoint.memory import MemorySaver

from src.helpdesk.graphs.support_graph import create_support_graph


def build_graph():

    intelligence = MagicMock()
    rag = MagicMock()

    intelligence.process_ticket.return_value = {
        "category": "General",
        "priority": "P3",
        "extracted_information": {
            "issue_summary": "A general IT issue",
            "affected_system": "Unknown",
            "requested_action": "No action",
            "business_impact": "Not specified",
        },
    }

    rag.answer_question.return_value = {
        "answer": "Test policy answer",
        "sources": [],
    }

    with (
        patch(
            "src.helpdesk.graphs.support_graph.TicketIntelligenceEngine",
            return_value=intelligence,
        ),
        patch(
            "src.helpdesk.graphs.support_graph.HelpDeskRAGPipeline",
            return_value=rag,
        ),
    ):
        graph = create_support_graph(
            checkpointer=MemorySaver()
        )

    action_patcher = patch(
        "src.helpdesk.graphs.support_graph.execute_action",
        return_value={"status": "NO_ACTION"},
    )

    mock_action = action_patcher.start()

    return graph, intelligence, rag, mock_action, action_patcher


def test_ambiguous_ticket_stops_for_clarification():

    graph, intelligence, rag, action, patcher = build_graph()

    try:
        result = graph.invoke(
            {
                "subject": "Account issue",
                "description": "My account is not working.",
                "employee_id": "EMP001",
            },
            config={
                "configurable": {
                    "thread_id": "clarify-1"
                }
            },
        )

        interrupts = result.get("__interrupt__", [])

        assert len(interrupts) == 1

        interrupt_data = interrupts[0].value

        assert interrupt_data["type"] == "clarification"
        assert interrupt_data["status"] == "WAITING_FOR_INFORMATION"
        assert interrupt_data["message"]

        rag.answer_question.assert_not_called()
        action.assert_not_called()

    finally:
        patcher.stop()


def test_specific_ticket_continues_normal_workflow():

    graph, intelligence, rag, action, patcher = build_graph()

    try:
        result = graph.invoke(
            {
                "subject": "VPN connection failure",
                "description": "My company VPN disconnects every few minutes.",
                "employee_id": "EMP001",
            },
            config={
                "configurable": {
                    "thread_id": "clarify-2"
                }
            },
        )

        assert result.get("clarification_result") is None

        rag.answer_question.assert_called_once()
        action.assert_called_once()

    finally:
        patcher.stop()


def test_security_incident_is_not_stopped_for_clarification():

    graph, intelligence, rag, action, patcher = build_graph()

    try:
        result = graph.invoke(
            {
                "subject": "Account hacked",
                "description": "My company account has been hacked.",
                "employee_id": "EMP001",
            },
            config={
                "configurable": {
                    "thread_id": "clarify-3"
                }
            },
        )

        assert result.get("clarification_result") is None

        rag.answer_question.assert_called_once()
        action.assert_called_once()

        assert result["escalation_result"]["escalated"] is True

    finally:
        patcher.stop()




from langgraph.types import Command


def test_clarification_response_resumes_workflow():

    graph, intelligence, rag, action, patcher = build_graph()

    config = {
        "configurable": {
            "thread_id": "clarify-resume-1"
        }
    }

    try:
        # ----------------------------------
        # 1. Submit ambiguous ticket
        # ----------------------------------

        initial_result = graph.invoke(
            {
                "subject": "Account issue",
                "description": "My account is not working.",
                "employee_id": "EMP001",
            },
            config=config,
        )

        # Verify workflow paused.
        interrupts = initial_result.get("__interrupt__", [])

        assert len(interrupts) == 1

        assert interrupts[0].value["type"] == "clarification"

        # Downstream agents must not execute yet.
        rag.answer_question.assert_not_called()
        action.assert_not_called()

        # ----------------------------------
        # 2. Employee submits clarification
        # ----------------------------------

        response = {
            "response": (
                "My Microsoft Outlook account "
                "is not syncing emails."
            )
        }

        resumed_result = graph.invoke(
            Command(resume=response),
            config=config,
        )

        # ----------------------------------
        # 3. Verify clarification was stored
        # ----------------------------------

        assert (
            resumed_result["clarification_result"]["status"]
            == "ANSWERED"
        )

        assert (
            resumed_result["clarification_response"]
            == response["response"]
        )

        assert (
            response["response"]
            in resumed_result["description"]
        )

        # ----------------------------------
        # 4. Verify workflow continued
        # ----------------------------------

        rag.answer_question.assert_called_once()
        action.assert_called_once()

        # Intake should not execute again.
        intelligence.process_ticket.assert_called_once()

        # Workflow should finish without another interrupt.
        assert not resumed_result.get("__interrupt__", [])

    finally:
        patcher.stop()
