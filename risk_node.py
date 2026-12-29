
from src.agents.state import SOCState


def risk_assessment_node(state: SOCState):

    print("\n[RISK NODE] Assessing incident risk...")

    alert_analysis = state.get("alert_analysis", {})
    threat_intel = state.get("threat_intel", {})
    security_logs = state.get("security_logs", {})
    evidence = state.get("evidence", [])

    risk_score = 0
    reasons = []

    # 1. Check alert analysis
    if alert_analysis.get("suspicious"):

        risk_score += 40

        reasons.append(
            "Suspicious authentication activity detected "
            "by the alert analyzer."
        )

    # 2. Examine actual MCP security logs
    log_results = security_logs.get("results", [])

    multiple_failed_logins_detected = False

    for log in log_results:

        event_type = str(
            log.get("event_type", "")
        ).lower()

        description = str(
            log.get("description", "")
        ).lower()

        is_failed_login = (
            "failed_login" in event_type
            or "failed login" in event_type
        )

        describes_multiple_attempts = (
            "multiple failed login" in description
            or "repeated failed login" in description
            or "multiple_failed_logins" in event_type
        )

        if is_failed_login and describes_multiple_attempts:

            multiple_failed_logins_detected = True
            break

    if multiple_failed_logins_detected:

        # Avoid adding the same alert signal twice
        if not alert_analysis.get("suspicious"):

            risk_score += 30

        reasons.append(
            "Security logs describe multiple failed login "
            "attempts. Further investigation is recommended."
        )

    # 3. Check threat intelligence
    if threat_intel.get("status") == "success":

        reputation = threat_intel.get("reputation", {})

        abuse_score = reputation.get(
            "abuseConfidenceScore", 0
        )

        if abuse_score >= 75:

            risk_score += 40

            reasons.append(
                "IP has a high abuse confidence score."
            )

        elif abuse_score >= 25:

            risk_score += 20

            reasons.append(
                "IP has a moderate abuse confidence score."
            )

    elif threat_intel.get("status") == "skipped":

        reasons.append(
            "Threat intelligence lookup was skipped; "
            "IP reputation remains unknown."
        )

    elif threat_intel.get("status") == "error":

        reasons.append(
            "Threat intelligence lookup failed; "
            "IP reputation could not be verified."
        )

    # 4. Keep score within 0-100
    risk_score = min(risk_score, 100)

    # 5. Determine risk level
    if risk_score >= 80:

        risk_level = "CRITICAL"

    elif risk_score >= 60:

        risk_level = "HIGH"

    elif risk_score >= 30:

        risk_level = "MEDIUM"

    else:

        risk_level = "LOW"

    # 6. Prepare risk assessment
    risk_assessment = {

        "risk_score": risk_score,

        "risk_level": risk_level,

        "reasons": reasons,

        "evidence_count": len(evidence),

        "requires_human_review": (
            risk_level in ["HIGH", "CRITICAL"]
        )
    }

    print(f"[RISK NODE] Risk Level: {risk_level}")
    print(f"[RISK NODE] Risk Score: {risk_score}")

    return {

        "risk_assessment": risk_assessment,

        "status": "risk_assessment_completed"
    }
