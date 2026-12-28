
from uuid import uuid4


def check_service_status(service_name):
    """
    Mock read-only tool to check an IT service.
    """

    print(f"\nChecking status of: {service_name}")

    # Simulated service information
    mock_services = {
        "vpn": "Operational",
        "email": "Operational",
        "company network": "Operational"
    }

    status = mock_services.get(
        service_name.lower(),
        "Status unavailable"
    )

    return {
        "tool": "check_service_status",
        "service": service_name,
        "status": status
    }


def request_password_reset(employee_id):
    """
    Mock sensitive operation.
    Does not actually reset a password.
    """

    print("\nPassword reset requested.")

    return {
        "tool": "request_password_reset",
        "request_id": str(uuid4()),
        "employee_id": employee_id,
        "status": "PENDING_APPROVAL",
        "message": (
            "Password reset requires explicit approval. "
            "No password has been changed."
        )
    }


def request_vpn_access(employee_id):
    """
    Mock sensitive operation.
    Does not actually provision VPN access.
    """

    print("\nVPN access request submitted for approval.")

    return {
        "tool": "request_vpn_access",
        "request_id": str(uuid4()),
        "employee_id": employee_id,
        "status": "PENDING_APPROVAL",
        "message": (
            "VPN access provisioning requires approval. "
            "No access has been granted."
        )
    }
