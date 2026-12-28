
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.helpdesk.priority_engine import TicketPriorityEngine


def main():

    engine = TicketPriorityEngine()

    test_tickets = [
        {
            "issue_summary": "Unable to connect to company VPN",
            "affected_system": "Company VPN",
            "requested_action": "Assist with VPN connection",
            "urgency_indicators": [],
            "business_impact": (
                "Unable to access internal project files, hindering work"
            )
        },
        {
            "issue_summary": "Company-wide network outage",
            "affected_system": "Company network",
            "requested_action": "Restore network access",
            "urgency_indicators": ["All employees affected"],
            "business_impact": "Entire organization cannot work"
        },
        {
            "issue_summary": "Request installation of VS Code",
            "affected_system": "VS Code",
            "requested_action": "Install software",
            "urgency_indicators": [],
            "business_impact": "Not specified"
        },
        {
            "issue_summary": "Employee account compromised",
            "affected_system": "Company account",
            "requested_action": "Secure the account",
            "urgency_indicators": ["Urgent"],
            "business_impact": "Unauthorized access to account"
        }
    ]

    print("\nTICKET PRIORITY ENGINE")
    print("=" * 60)

    for index, ticket in enumerate(test_tickets, start=1):

        result = engine.assess(ticket)

        print(f"\nTicket {index}")
        print("Issue:", ticket["issue_summary"])
        print("Priority:", result["priority"])
        print("Level:", result["level"])
        print("Reason:", result["reason"])


if __name__ == "__main__":
    main()
