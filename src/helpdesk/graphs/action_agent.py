
from typing import Any

from src.helpdesk.tools.it_tools import (
    check_service_status,
    request_password_reset,
    request_vpn_access
)


def execute_action(
    extracted_info: dict[str, Any],
    employee_id: str | None = None
):

    requested_action = extracted_info.get(
        "requested_action", ""
    ).lower()

    issue_summary = extracted_info.get(
        "issue_summary", ""
    ).lower()

    combined_text = f"{requested_action} {issue_summary}"

    print("\nExecuting Action Agent...")

    # Case 1: Explicit password reset request
    if "password reset" in combined_text or "reset password" in combined_text:

        if not employee_id:
            return {
                "action": "password_reset",
                "status": "MISSING_EMPLOYEE_ID",
                "message": "Employee ID is required."
            }

        return request_password_reset(employee_id)

    # Case 2: Explicit VPN access provisioning request
    if "vpn access" in combined_text or "provision vpn" in combined_text:

        if not employee_id:
            return {
                "action": "vpn_access",
                "status": "MISSING_EMPLOYEE_ID",
                "message": "Employee ID is required."
            }

        return request_vpn_access(employee_id)

    # Case 3: VPN connection issue — read-only status check
    if "vpn" in combined_text:
        return check_service_status("vpn")

    # No matching tool
    return {
        "action": "none",
        "status": "NO_ACTION",
        "message": "No supported IT action was identified."
    }
