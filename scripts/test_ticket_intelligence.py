
import sys
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.helpdesk.ticket_intelligence import TicketIntelligenceEngine


def main():

    engine = TicketIntelligenceEngine()

    subject = "Unable to connect to company VPN"

    description = (
        "I have been unable to connect to the company VPN "
        "since this morning. I cannot access internal project "
        "files and need IT assistance."
    )

    result = engine.process_ticket(
        subject=subject,
        description=description
    )

    print("\nCOMPLETE TICKET INTELLIGENCE RESULT")
    print("=" * 70)

    print(json.dumps(result, indent=4))


if __name__ == "__main__":
    main()
