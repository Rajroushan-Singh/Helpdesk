
from typing import TypedDict, Any

from langgraph.graph import StateGraph, START, END

from src.helpdesk.ticket_intelligence import TicketIntelligenceEngine


# 1. Define shared graph state
class IntakeState(TypedDict):
    subject: str
    description: str
    ticket_intelligence: dict[str, Any]


# 2. Build the Intake Agent graph
def create_intake_graph(model_path=None):

    # Initialize the existing intelligence engine
    intelligence_engine = TicketIntelligenceEngine(
        model_path=model_path
    )

    # 3. Intake Agent node
    def intake_agent(state: IntakeState):

        print("\nExecuting Intake Agent...")

        result = intelligence_engine.process_ticket(
            subject=state["subject"],
            description=state["description"]
        )

        return {
            "ticket_intelligence": result
        }

    # 4. Construct the graph
    builder = StateGraph(IntakeState)

    builder.add_node("intake_agent", intake_agent)

    builder.add_edge(START, "intake_agent")
    builder.add_edge("intake_agent", END)

    return builder.compile()
