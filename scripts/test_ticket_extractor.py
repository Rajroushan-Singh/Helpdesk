
import sys
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.helpdesk.ticket_extractor import TicketExtractor


def main():

    extractor = TicketExtractor()

    subject = "Unable to connect to company VPN"

    description = (
        "I have been unable to connect to the company VPN "
        "since this morning. I cannot access internal project "
        "files and need IT assistance."
    )

    result = extractor.extract(
        subject=subject,
        description=description
    )

    print("\nTICKET INFORMATION EXTRACTION")
    print("=" * 60)

    print(json.dumps(result, indent=4))


if __name__ == "__main__":
    main()
