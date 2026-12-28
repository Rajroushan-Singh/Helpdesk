
from typing import Any

from src.helpdesk.graphs.state import (
    SupportState,
    EscalationResult,
)


SECURITY_KEYWORDS = (
    "hacked",
    "hacking",
    "phishing",
    "ransomware",
    "malware",
    "data breach",
    "data leak",
    "unauthorized access",
    "account compromised",
    "security incident",
)


NO_ACTION_VALUES = {
    "",
    "none",
    "no action",
    "no action required",
    "not applicable",
    "n/a",
}


def _get_priority(ticket_intelligence: dict[str, Any]) -> str:

    priority_data = ticket_intelligence.get("priority") or {}

    if isinstance(priority_data, str):
        return priority_data.upper()

    if isinstance(priority_data, dict):

        value = (
            priority_data.get("priority")
            or priority_data.get("level")
            or ""
        )

        return str(value).upper()

    return ""


def run_escalation_agent(
    state: SupportState,
) -> dict[str, EscalationResult | None]:
    """
    Evaluate a ticket and create a structured human-support handoff
    when escalation is necessary.
    """

    print("\nExecuting Escalation Agent...")

    subject = state.get("subject", "")
    description = state.get("description", "")
    employee_id = state.get("employee_id")

    intelligence = state.get("ticket_intelligence") or {}
    extracted = intelligence.get("extracted_information") or {}

    action_result = state.get("action_result") or {}

    priority = _get_priority(intelligence)

    requested_action = str(
        extracted.get("requested_action") or ""
    )

    normalized_action = " ".join(
        requested_action.lower().split()
    )

    affected_system = str(
        extracted.get("affected_system") or "Unknown"
    )

    issue_summary = str(
        extracted.get("issue_summary") or subject
    )

    business_impact = str(
        extracted.get("business_impact") or "Not specified"
    )

    reasons = []

    # Rule 1: Critical and high-priority tickets.
    if priority in ("P1", "P2"):

        reasons.append(
            f"Ticket priority is {priority}."
        )

    # Rule 2: Security-related incidents.
    combined_text = " ".join([
        subject,
        description,
        issue_summary,
        requested_action,
    ]).lower()

    if any(
        keyword in combined_text
        for keyword in SECURITY_KEYWORDS
    ):

        reasons.append(
            "Potential security-related incident requires human review."
        )

    # Rule 3: Unsupported or failed actions.
    action_status = str(
        action_result.get("status") or ""
    ).upper()

    if action_status in ("FAILED", "ERROR", "UNSUPPORTED"):

        reasons.append(
            f"IT action could not be completed. Status: {action_status}."
        )

    # Rule 4: Unsupported requested operations.
    # Do not escalate when the ticket explicitly requires no action.
    if (
        action_status == "NO_ACTION"
        and normalized_action not in NO_ACTION_VALUES
    ):

        reasons.append(
            "The requested operation is not supported by available IT tools."
        )

    # No escalation required.
    if not reasons:

        print("No escalation required.")

        return {
            "escalation_result": None
        }

    # Prepare the human-support handoff.
    handoff = {
        "escalated": True,
        "status": "OPEN",
        "employee_id": employee_id,
        "subject": subject,
        "priority": priority or "UNKNOWN",
        "issue_summary": issue_summary,
        "affected_system": affected_system,
        "requested_action": requested_action,
        "business_impact": business_impact,
        "description": description,
        "escalation_reasons": reasons,
        "action_status": action_status or "NOT_AVAILABLE",
        "approval_status": (
            (state.get("approval_result") or {}).get("status")
        ),
        "handoff_summary": (
            f"Human support required for {issue_summary}. "
            f"Affected system: {affected_system}. "
            f"Business impact: {business_impact}. "
            f"Reason: {' '.join(reasons)}"
        ),
    }

    print("Ticket requires human escalation.")

    return {
        "escalation_result": handoff
    }
