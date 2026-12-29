from typing import TypedDict, Any


class SOCState(TypedDict, total=False):

    # Alert information
    alert: dict[str, Any]
    normalized_alert: dict[str, Any]
    alert_analysis: dict[str, Any]

    # MCP investigation results
    threat_intel: dict[str, Any]
    security_logs: dict[str, Any]

    # RAG information
    retrieved_contexts: list[str]

    # Correlated evidence
    evidence: list[dict[str, Any]]

    # Risk and reporting
    risk_assessment: dict[str, Any]
    incident_report: dict[str, Any]

    # Workflow management
    errors: list[str]
    status: str
    human_review_decision: str