import ipaddress

from dotenv import load_dotenv

from src.agents.state import SOCState
from src.ingestion.threat_intel import check_ip_reputation

# Load environment variables from .env
load_dotenv()


def threat_intel_node(state: SOCState):

    print("\n[THREAT INTEL NODE] Checking IP reputation...")

    alert = state.get("alert", {})
    source_ip = alert.get("source_ip")

    if not source_ip:
        print("[THREAT INTEL NODE] No source IP found.")

        return {
            "threat_intel": {
                "status": "skipped",
                "reason": "No source IP found."
            },
            "status": "threat_intel_skipped"
        }

    # Validate IP address
    try:
        ip = ipaddress.ip_address(source_ip)
    except ValueError:
        return {
            "threat_intel": {
                "status": "invalid_ip",
                "ip_address": source_ip,
                "reason": "Invalid IP address format."
            },
            "status": "threat_intel_failed"
        }

    # Private IPs cannot be checked using public IP reputation
    if not ip.is_global:
        print(f"[THREAT INTEL NODE] Skipping non-public IP: {source_ip}")

        return {
            "threat_intel": {
                "status": "skipped",
                "ip_address": source_ip,
                "reason": "Private or non-public IP address."
            },
            "status": "threat_intel_skipped"
        }

    # Check public IP reputation using AbuseIPDB
    try:
        reputation = check_ip_reputation(source_ip)

        print("[THREAT INTEL NODE] IP reputation retrieved.")

        return {
            "threat_intel": {
                "status": "success",
                "ip_address": source_ip,
                "reputation": reputation
            },
            "status": "threat_intel_completed"
        }

    except Exception as error:
        print(f"[THREAT INTEL NODE] Error: {error}")

        return {
            "threat_intel": {
                "status": "error",
                "ip_address": source_ip,
                "reason": str(error)
            },
            "errors": state.get("errors", []) + [
                f"Threat intelligence error: {error}"
            ],
            "status": "threat_intel_failed"
        }