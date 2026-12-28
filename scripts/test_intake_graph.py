
import sys
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.helpdesk.graphs.intake_graph import create_intake_graph


def main():

    # Create the LangGraph workflow
    graph = create_intake_graph()

    # Incoming employee ticket
    initial_state = {
        "subject": "Unable to connect to company VPN",
        "description": (
            "I have been unable to connect to the company VPN "
            "since this morning. I cannot access internal project "
            "files and need IT assistance."
        ),
        "ticket_intelligence": {}
    }

    # Execute the graph
    result = graph.invoke(initial_state)

    print("\nLANGGRAPH INTAKE AGENT RESULT")
    print("=" * 70)

    print(
        json.dumps(
            result["ticket_intelligence"],
            indent=4
        )
    )


if __name__ == "__main__":
    main()
