
from typing import TypedDict

from langgraph.graph import StateGraph, START, END


# 1. Define shared graph state
class TicketState(TypedDict):
    subject: str
    description: str
    normalized_ticket: str
    is_valid: bool
    message: str


# 2. Node: Ticket Intake
def ticket_intake(state: TicketState):

    print("\nExecuting Ticket Intake Node...")

    normalized_ticket = (
        f"Subject: {state['subject'].strip()}\n"
        f"Description: {state['description'].strip()}"
    )

    return {
        "normalized_ticket": normalized_ticket
    }


# 3. Node: Ticket Validation
def ticket_validation(state: TicketState):

    print("\nExecuting Ticket Validation Node...")

    is_valid = bool(
        state["subject"].strip()
        and state["description"].strip()
    )

    return {
        "is_valid": is_valid
    }


# 4. Conditional routing function
def route_ticket(state: TicketState):

    if state["is_valid"]:
        return "valid"

    return "invalid"


# 5. Node: Continue processing
def continue_processing(state: TicketState):

    print("\nExecuting Continue Processing Node...")

    return {
        "message": "Ticket is valid. Ready for further processing."
    }


# 6. Node: Request clarification
def request_clarification(state: TicketState):

    print("\nExecuting Clarification Node...")

    return {
        "message": "Ticket information is incomplete. Please provide subject and description."
    }


# 7. Build graph
def create_ticket_graph():

    builder = StateGraph(TicketState)

    builder.add_node("ticket_intake", ticket_intake)
    builder.add_node("ticket_validation", ticket_validation)
    builder.add_node("continue_processing", continue_processing)
    builder.add_node("request_clarification", request_clarification)

    builder.add_edge(START, "ticket_intake")
    builder.add_edge("ticket_intake", "ticket_validation")

    # Conditional edge
    builder.add_conditional_edges(
        "ticket_validation",
        route_ticket,
        {
            "valid": "continue_processing",
            "invalid": "request_clarification"
        }
    )

    builder.add_edge("continue_processing", END)
    builder.add_edge("request_clarification", END)

    return builder.compile()
