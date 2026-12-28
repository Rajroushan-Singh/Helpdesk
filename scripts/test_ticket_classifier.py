
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.helpdesk.ticket_classifier import TicketClassifier


MODEL_PATH = PROJECT_ROOT / "neuradesk_ticket_classifier.pkl"


def main():

    classifier = TicketClassifier(MODEL_PATH)

    test_tickets = [
        {
            "subject": "Laptop not turning on",
            "description": "My company laptop suddenly stopped working."
        },
        {
            "subject": "Unable to connect to VPN",
            "description": "The company VPN connection keeps failing."
        },
        {
            "subject": "Password reset request",
            "description": "I forgot my password and cannot log in."
        },
        {
            "subject": "Suspicious phishing email",
            "description": "I received an email asking for my company credentials."
        },
        {
            "subject": "Software installation request",
            "description": "I need permission to install Python on my work laptop."
        }
    ]

    print("\nTICKET CLASSIFICATION RESULTS")
    print("=" * 70)

    for ticket in test_tickets:

        result = classifier.predict(
            ticket["subject"],
            ticket["description"]
        )

        print("\nSubject:", ticket["subject"])
        print("Predicted Category:", result["category"])
        print("-" * 70)


if __name__ == "__main__":
    main()
