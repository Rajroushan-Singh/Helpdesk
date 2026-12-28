
import sys
import json
from pathlib import Path

from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.helpdesk.graphs.support_graph import create_support_graph


def main():

    checkpointer = MemorySaver()

    graph = create_support_graph(
        checkpointer=checkpointer
    )

    config = {
        "configurable": {
            "thread_id": "support-password-reset-001"
        }
    }

    ticket = {
    "subject": "Unable to connect to company VPN",
    "description": (
        "I cannot connect to the company VPN "
        "and cannot access internal project files."
    ),
    "employee_id": "EMP001"
}

    print("\nSTARTING HELPDESK SUPPORT WORKFLOW")
    print("=" * 60)

    # Start the workflow
    result = graph.invoke(
        ticket,
        config=config
    )

    # Check whether administrator approval is required
    if "__interrupt__" in result:

        print("\nADMINISTRATOR APPROVAL REQUIRED")
        print("-" * 60)

        interrupt_info = result["__interrupt__"][0]

        print(json.dumps(
            interrupt_info.value,
            indent=4
        ))

        # Simulate administrator response
        administrator_decision = {
            "decision": "reject",
            "approver": "admin_001"
        }

        print("\nADMINISTRATOR DECISION")
        print(administrator_decision)

        # Resume the same workflow
        result = graph.invoke(
            Command(resume=administrator_decision),
            config=config
        )

    print("\nFINAL SUPPORT WORKFLOW RESULT")
    print("=" * 60)

    print("\nTICKET INTELLIGENCE")
    print(json.dumps(
        result["ticket_intelligence"],
        indent=4
    ))

    print("\nACTION RESULT")
    print(json.dumps(
        result["action_result"],
        indent=4
    ))

    print("\nAPPROVAL RESULT")
    print(json.dumps(
        result.get("approval_result"),
        indent=4
    ))


if __name__ == "__main__":
    main()
