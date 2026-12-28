
from typing import Literal

from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt

from src.helpdesk.graphs.state import SupportState

from src.helpdesk.ticket_intelligence import TicketIntelligenceEngine
from src.helpdesk.rag_pipeline import HelpDeskRAGPipeline

from src.helpdesk.graphs.action_agent import execute_action
from src.helpdesk.graphs.escalation_agent import run_escalation_agent
from src.helpdesk.graphs.clarification_agent import (
    run_clarification_agent,
)


# ==================================================
# CREATE SUPPORT GRAPH
# ==================================================

def create_support_graph(model_path=None, checkpointer=None):

    intelligence_engine = TicketIntelligenceEngine(
        model_path=model_path
    )

    rag_pipeline = HelpDeskRAGPipeline()

    # ----------------------------------------------
    # 1. INTAKE AGENT
    # ----------------------------------------------

    def intake_agent(state: SupportState):

        print("\nExecuting Intake Agent...")

        result = intelligence_engine.process_ticket(
            subject=state["subject"],
            description=state["description"],
        )

        return {
            "ticket_intelligence": result
        }

    # ----------------------------------------------
    # 2. CLARIFICATION AGENT
    # ----------------------------------------------

    def clarification_agent(state: SupportState):

        print("\nExecuting Clarification Agent...")

        result = run_clarification_agent(state)

        clarification = result.get("clarification_result")

        # No clarification required.
        if not clarification or not clarification.get("required"):

            return {
                "clarification_result": None
            }

        print("\nWaiting for employee clarification...")

        # Pause workflow until employee responds.
        response = interrupt({
            "type": "clarification",
            "message": clarification["question"],
            "status": "WAITING_FOR_INFORMATION",
        })

        # Validate response.
        if not isinstance(response, dict):

            raise ValueError(
                "Invalid clarification response."
            )

        clarification_text = response.get(
            "response", ""
        )

        if not isinstance(clarification_text, str):

            raise ValueError(
                "Clarification response must be text."
            )

        clarification_text = clarification_text.strip()

        if not clarification_text:

            raise ValueError(
                "Clarification response cannot be empty."
            )

        print("\nEmployee clarification received.")

        updated_description = (
            f"{state['description']}\n\n"
            f"Employee clarification: {clarification_text}"
        )

        return {
            "description": updated_description,
            "clarification_response": clarification_text,

            "clarification_result": {
                "required": False,
                "status": "ANSWERED",
                "question": clarification["question"],
                "response": clarification_text,
            },
        }

    # ----------------------------------------------
    # ROUTING AFTER CLARIFICATION
    # ----------------------------------------------

    def route_after_intake(
        state: SupportState,
    ) -> Literal["clarification", "knowledge"]:

        result = state.get("clarification_result")

        if result and result.get("required"):

            return "clarification"

        return "knowledge"

    # ----------------------------------------------
    # 3. KNOWLEDGE AGENT
    # ----------------------------------------------

    def knowledge_agent(state: SupportState):

        print("\nExecuting Knowledge Agent...")

        extracted = (
            state["ticket_intelligence"]
            ["extracted_information"]
        )

        question = (
            f"Issue: {extracted['issue_summary']}\n"
            f"Affected system: {extracted['affected_system']}\n"
            f"Requested action: {extracted['requested_action']}\n"
            f"Business impact: {extracted['business_impact']}\n"
            f"Ticket description: {state['description']}"
        )

        result = rag_pipeline.answer_question(question)

        return {
            "knowledge_result": result
        }

    # ----------------------------------------------
    # 4. ACTION AGENT
    # ----------------------------------------------

    def action_agent(state: SupportState):

        print("\nExecuting Action Agent...")

        extracted = (
            state["ticket_intelligence"]
            ["extracted_information"]
        )

        result = execute_action(
            extracted_info=extracted,
            employee_id=state.get("employee_id"),
        )

        return {
            "action_result": result
        }

    # ----------------------------------------------
    # ROUTING AFTER ACTION
    # ----------------------------------------------

    def route_after_action(
        state: SupportState,
    ) -> Literal["approval", "escalation"]:

        action_result = state.get("action_result") or {}

        if action_result.get("status") == "PENDING_APPROVAL":

            return "approval"

        return "escalation"

    # ----------------------------------------------
    # 5. HUMAN APPROVAL NODE
    # ----------------------------------------------

    def approval_node(state: SupportState):

        action_result = state["action_result"]

        print("\nWaiting for administrator approval...")

        decision = interrupt({
            "message": "Sensitive IT operation requires approval.",
            "tool": action_result.get("tool"),
            "request_id": action_result.get("request_id"),
            "employee_id": action_result.get("employee_id"),
            "requested_action": action_result.get("tool"),
            "options": ["approve", "reject"],
        })

        if not isinstance(decision, dict):

            raise ValueError(
                "Invalid approval decision."
            )

        decision_value = decision.get(
            "decision", ""
        )

        if not isinstance(decision_value, str):

            raise ValueError(
                "Decision must be text."
            )

        decision_value = decision_value.lower()

        if decision_value not in ["approve", "reject"]:

            raise ValueError(
                "Invalid decision. Use approve or reject."
            )

        final_status = (
            "APPROVED"
            if decision_value == "approve"
            else "REJECTED"
        )

        print(f"\nApproval decision: {final_status}")

        return {
            "approval_result": {
                "request_id": action_result.get("request_id"),
                "employee_id": action_result.get("employee_id"),
                "tool": action_result.get("tool"),
                "decision": decision_value,
                "approver": decision.get("approver"),
                "status": final_status,
            }
        }

    # ----------------------------------------------
    # 6. ESCALATION AGENT
    # ----------------------------------------------

    def escalation_agent(state: SupportState):

        print("\nExecuting Escalation Agent...")

        return run_escalation_agent(state)

    # ----------------------------------------------
    # BUILD GRAPH
    # ----------------------------------------------

    builder = StateGraph(SupportState)

    builder.add_node(
        "intake_agent",
        intake_agent,
    )

    builder.add_node(
        "clarification_agent",
        clarification_agent,
    )

    builder.add_node(
        "knowledge_agent",
        knowledge_agent,
    )

    builder.add_node(
        "action_agent",
        action_agent,
    )

    builder.add_node(
        "approval_node",
        approval_node,
    )

    builder.add_node(
        "escalation_agent",
        escalation_agent,
    )

    # ----------------------------------------------
    # GRAPH EDGES
    # ----------------------------------------------

    builder.add_edge(
        START,
        "intake_agent",
    )

    builder.add_edge(
        "intake_agent",
        "clarification_agent",
    )

    builder.add_conditional_edges(
        "clarification_agent",
        route_after_intake,
        {
            "clarification": END,
            "knowledge": "knowledge_agent",
        },
    )

    builder.add_edge(
        "knowledge_agent",
        "action_agent",
    )

    builder.add_conditional_edges(
        "action_agent",
        route_after_action,
        {
            "approval": "approval_node",
            "escalation": "escalation_agent",
        },
    )

    builder.add_edge(
        "approval_node",
        "escalation_agent",
    )

    builder.add_edge(
        "escalation_agent",
        END,
    )

    # ----------------------------------------------
    # COMPILE GRAPH
    # ----------------------------------------------

    support_graph = builder.compile(
        checkpointer=checkpointer
    )

    print("\nNeuraDesk Support Graph compiled successfully.")

    return support_graph
