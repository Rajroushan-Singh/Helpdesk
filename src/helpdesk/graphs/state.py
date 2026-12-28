from typing import Any, TypedDict, Literal


class ExtractedInformation(TypedDict, total=False):
    issue_summary: str
    affected_system: str
    requested_action: str
    urgency_indicators: list[str]
    business_impact: str


class TicketIntelligenceResult(TypedDict, total=False):
    category: str
    priority: str | dict[str, Any]
    extracted_information: ExtractedInformation


class ClarificationResult(TypedDict, total=False):
    required: bool
    status: str
    question: str
    response: str


class ApprovalResult(TypedDict, total=False):
    request_id: str | None
    employee_id: str | None
    tool: str | None
    decision: Literal["approve", "reject"]
    approver: str | None
    status: Literal["APPROVED", "REJECTED"]


class EscalationResult(TypedDict, total=False):
    escalated: bool
    status: str
    employee_id: str | None
    subject: str
    priority: str
    issue_summary: str
    affected_system: str
    requested_action: str
    business_impact: str
    description: str
    escalation_reasons: list[str]
    action_status: str
    approval_status: str | None
    handoff_summary: str


class SupportState(TypedDict, total=False):
    ticket_id: str
    subject: str
    description: str
    employee_id: str | None

    ticket_intelligence: TicketIntelligenceResult
    knowledge_result: dict[str, Any]
    action_result: dict[str, Any]
    approval_result: ApprovalResult
    escalation_result: EscalationResult | None

    clarification_result: ClarificationResult | None
    clarification_response: str