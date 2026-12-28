
from typing import TypedDict, Any

from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt

from src.helpdesk.tools.it_tools import request_password_reset


class ApprovalState(TypedDict):
    employee_id: str
    request_result: dict[str, Any]
    approval_decision: dict[str, Any]
    final_status: str


def create_approval_graph():

    def create_request(state: ApprovalState):

        print("\nCreating password reset request...")

        result = request_password_reset(
            state["employee_id"]
        )

        return {
            "request_result": result
        }

    def approval_node(state: ApprovalState):

        request = state["request_result"]

        print("\nWaiting for administrator approval...")

        # Pause the graph until an administrator responds.
        decision = interrupt({
            "message": "Password reset requires approval.",
            "request_id": request["request_id"],
            "employee_id": request["employee_id"],
            "requested_action": "Password reset",
            "options": ["approve", "reject"]
        })

        decision_value = decision.get("decision", "").lower()

        if decision_value not in ["approve", "reject"]:
            raise ValueError(
                "Invalid approval decision. Use approve or reject."
            )

        if decision_value == "approve":

            print("\nAdministrator approved the request.")

            return {
                "approval_decision": decision,
                "final_status": "APPROVED"
            }

        print("\nAdministrator rejected the request.")

        return {
            "approval_decision": decision,
            "final_status": "REJECTED"
        }

    builder = StateGraph(ApprovalState)

    builder.add_node("create_request", create_request)
    builder.add_node("approval_node", approval_node)

    builder.add_edge(START, "create_request")
    builder.add_edge("create_request", "approval_node")
    builder.add_edge("approval_node", END)

    return builder
