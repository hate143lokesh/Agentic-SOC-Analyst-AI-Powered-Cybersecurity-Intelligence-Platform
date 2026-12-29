
from src.agents.state import SOCState
from src.llm.model import get_chat_model


def incident_report_node(state: SOCState):

    print("\n[REPORT NODE] Generating incident report...")

    alert = state.get("alert", {})
    analysis = state.get("alert_analysis", {})
    threat_intel = state.get("threat_intel", {})
    evidence = state.get("evidence", [])
    risk = state.get("risk_assessment", {})
    contexts = state.get("retrieved_contexts", [])

    prompt = f"""
You are a professional SOC analyst.

Generate a structured cybersecurity incident report
using only the supplied investigation information.

ALERT DETAILS:
{alert}

ALERT ANALYSIS:
{analysis}

THREAT INTELLIGENCE:
{threat_intel}

COLLECTED EVIDENCE:
{evidence}

RISK ASSESSMENT:
{risk}

RETRIEVED KNOWLEDGE:
{contexts}

REPORT FORMAT:

1. Incident Summary
2. Alert Details
3. Threat Intelligence Findings
4. MITRE ATT&CK Mapping
5. Evidence Analysis
6. Risk Assessment
7. Recommended Investigation Steps
8. Limitations and Uncertainties

RULES:
- Do not invent facts or evidence.
- Separate observed facts from recommendations.
- Clearly mention when threat intelligence is unavailable.
- Do not claim an IP is malicious without evidence.
- Do not recommend automatic account blocking.
- Keep the report professional and concise.
"""

    try:
        model = get_chat_model()
        response = model.invoke(prompt)

        report = {
            "title": "SOC Security Incident Report",
            "content": response.content,
            "risk_level": risk.get("risk_level", "UNKNOWN")
        }

        print("[REPORT NODE] Incident report generated.")

        return {
            "incident_report": report,
            "status": "incident_report_completed"
        }

    except Exception as error:

        print(f"[REPORT NODE] Error: {error}")

        return {
            "incident_report": {
                "status": "failed",
                "reason": str(error)
            },
            "errors": state.get("errors", []) + [
                f"Incident report generation error: {error}"
            ],
            "status": "incident_report_failed"
        }
