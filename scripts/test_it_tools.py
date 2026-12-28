
import sys
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.helpdesk.tools.it_tools import (
    check_service_status,
    request_password_reset,
    request_vpn_access
)


def main():

    print("\nIT TOOLS TEST")
    print("=" * 60)

    # Test 1: Read-only operation
    result1 = check_service_status("vpn")

    print("\nSERVICE STATUS RESULT")
    print(json.dumps(result1, indent=4))

    # Test 2: Password reset request
    result2 = request_password_reset("EMP001")

    print("\nPASSWORD RESET RESULT")
    print(json.dumps(result2, indent=4))

    # Test 3: VPN access request
    result3 = request_vpn_access("EMP002")

    print("\nVPN ACCESS RESULT")
    print(json.dumps(result3, indent=4))


if __name__ == "__main__":
    main()
