
import sys
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.helpdesk.graphs.action_agent import execute_action


def main():

    print("\nACTION AGENT TEST")
    print("=" * 60)

    test_cases = [
        {
            "name": "VPN connection issue",
            "info": {
                "issue_summary": "Unable to connect to company VPN",
                "requested_action": "Assist with VPN connection"
            },
            "employee_id": None
        },
        {
            "name": "Password reset",
            "info": {
                "issue_summary": "Employee forgot password",
                "requested_action": "Reset password"
            },
            "employee_id": "EMP001"
        },
        {
            "name": "VPN access request",
            "info": {
                "issue_summary": "Employee needs VPN access",
                "requested_action": "Request VPN access"
            },
            "employee_id": "EMP002"
        },
        {
            "name": "Unsupported request",
            "info": {
                "issue_summary": "Laptop screen brightness issue",
                "requested_action": "Help adjust brightness"
            },
            "employee_id": None
        }
    ]

    for case in test_cases:

        print(f"\nTEST: {case['name']}")
        print("-" * 60)

        result = execute_action(
            extracted_info=case["info"],
            employee_id=case["employee_id"]
        )

        print(json.dumps(result, indent=4))


if __name__ == "__main__":
    main()
