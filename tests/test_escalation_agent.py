
from src.helpdesk.graphs.escalation_agent import run_escalation_agent


def make_state(
    priority="P3",
    description="My laptop is running slowly.",
    action_status="SUCCESS",
    requested_action="Check laptop performance",
):
    return {
        "subject": "Laptop issue",
        "description": description,
        "employee_id": "EMP001",
        "ticket_intelligence": {
            "priority": {
                "priority": priority
            },
            "extracted_information": {
                "issue_summary": "Laptop issue",
                "affected_system": "Laptop",
                "requested_action": requested_action,
                "business_impact": "Work is affected"
            }
        },
        "knowledge_result": {},
        "action_result": {
            "status": action_status
        }
    }


def test_normal_ticket_does_not_escalate():

    result = run_escalation_agent(make_state())

    assert result["escalation_result"] is None


def test_critical_ticket_escalates():

    result = run_escalation_agent(
        make_state(priority="P1")
    )

    escalation = result["escalation_result"]

    assert escalation["escalated"] is True
    assert escalation["status"] == "OPEN"
    assert escalation["priority"] == "P1"


def test_security_incident_escalates():

    result = run_escalation_agent(
        make_state(
            description="My company account has been hacked."
        )
    )

    escalation = result["escalation_result"]

    assert escalation["escalated"] is True
    assert any(
        "security" in reason.lower()
        for reason in escalation["escalation_reasons"]
    )


def test_unsupported_action_escalates():

    result = run_escalation_agent(
        make_state(
            action_status="NO_ACTION",
            requested_action="Recover deleted company database"
        )
    )

    assert result["escalation_result"]["escalated"] is True
