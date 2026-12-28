
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.helpdesk.graphs.basic_graph import create_ticket_graph


def main():

    graph = create_ticket_graph()

    test_tickets = [
        {
            "subject": "Unable to connect to company VPN",
            "description": (
                "I cannot access internal project files "
                "because the company VPN is not working."
            ),
            "normalized_ticket": "",
            "is_valid": False,
            "message": ""
        },
        {
            "subject": "Password reset request",
            "description": "",
            "normalized_ticket": "",
            "is_valid": False,
            "message": ""
        }
    ]

    for index, ticket in enumerate(test_tickets, start=1):

        print("\n" + "=" * 60)
        print(f"TEST TICKET {index}")
        print("=" * 60)

        result = graph.invoke(ticket)

        print("\nFinal Result:")
        print("Valid:", result["is_valid"])
        print("Message:", result["message"])


if __name__ == "__main__":
    main()
