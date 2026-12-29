from src.ingestion.alert_schema import SecurityAlert
from src.ingestion.threat_intel import check_ip_reputation
from src.chains.alert_analyzer import build_alert_analyzer, parser


def process_alert(raw_alert: dict):

    # Step 1: Validate alert
    normalized_alert = SecurityAlert(**raw_alert)

    # Step 2: Threat intelligence lookup
    threat_intel = None

    if normalized_alert.source_ip:
        threat_intel = check_ip_reputation(
            normalized_alert.source_ip
        )

    # Step 3: Combine alert and intelligence
    alert_context = {
        "security_alert": normalized_alert.model_dump(),
        "threat_intelligence": threat_intel
    }

    # Step 4: Send combined context to LLM
    analyzer = build_alert_analyzer()

    result = analyzer.invoke({
        "alert": str(alert_context),
        "format_instructions": parser.get_format_instructions()
    })

    return {
        "normalized_alert": normalized_alert,
        "threat_intelligence": threat_intel,
        "analysis": result
    }