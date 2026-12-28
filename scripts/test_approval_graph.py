
import sys
from pathlib import Path

from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.helpdesk.graphs.approval_graph import create_approval_graph


def main():

    # In-memory checkpointer for this demonstration.
    checkpointer = MemorySaver()

    graph = create_approval_graph().compile(
        checkpointer=checkpointer
    )

    # Each workflow needs a unique thread ID.
    config = {
        "configurable": {
            "thread_id": "password-reset-001"
        }
    }

    initial_state = {
        "employee_id": "EMP001"
    }

    print("\nSTARTING APPROVAL WORKFLOW")
    print("=" * 60)

    # Step 1: Start workflow.
    result = graph.invoke(
        initial_state,
        config=config
    )

    # Step 2: Display interruption.
    if "__interrupt__" in result:

        print("\nAPPROVAL REQUIRED")
        print("-" * 60)

        interrupt_info = result["__interrupt__"][0]

        print(interrupt_info.value)

    # Step 3: Simulate administrator response.
    # Change "approve" to "reject" to test rejection.
    administrator_decision = {
        "decision": "approve",
        "approver": "admin_001"
    }

    print("\nADMINISTRATOR DECISION")
    print(administrator_decision)

    # Step 4: Resume the paused workflow.
    final_result = graph.invoke(
        Command(resume=administrator_decision),
        config=config
    )

    print("\nFINAL APPROVAL RESULT")
    print("=" * 60)

    print("Request:", final_result["request_result"])
    print("Decision:", final_result["approval_decision"])
    print("Final status:", final_result["final_status"])


if __name__ == "__main__":
    main()
