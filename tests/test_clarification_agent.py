
import pytest

from src.helpdesk.graphs.clarification_agent import (
    run_clarification_agent,
)


@pytest.mark.parametrize(
    "subject, description",
    [
        ("Account issue", "My account is not working."),
        ("Access request", "I need access."),
        ("Computer issue", "Something strange happened on my computer."),
        ("System error", "My system is showing an error."),
        ("Settings", "Can you change my settings?"),
    ],
)
def test_ambiguous_ticket_requires_clarification(subject, description):
    result = run_clarification_agent({
        "subject": subject,
        "description": description,
    })

    assert result["clarification_result"]["required"] is True
    assert result["clarification_result"]["status"] == (
        "WAITING_FOR_INFORMATION"
    )
    assert result["clarification_result"]["question"]


@pytest.mark.parametrize(
    "description",
    [
        "My account has been hacked.",
        "I received a phishing email.",
        "My computer has ransomware.",
        "I noticed unauthorized access to my account.",
    ],
)
def test_security_incident_does_not_trigger_clarification(description):
    result = run_clarification_agent({
        "subject": "Security incident",
        "description": description,
    })

    assert result["clarification_result"] is None


def test_specific_ticket_does_not_require_clarification():
    result = run_clarification_agent({
        "subject": "VPN connection failure",
        "description": (
            "The company VPN disconnects every five minutes "
            "when I work remotely."
        ),
    })

    assert result["clarification_result"] is None
