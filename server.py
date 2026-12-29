
import ipaddress

from mcp.server.fastmcp import FastMCP

from src.ingestion.threat_intel import (
    check_ip_reputation as lookup_ip_reputation
)

from src.ingestion.log_search import search_security_logs


# =====================================================
# CREATE MCP SERVER
# =====================================================

mcp = FastMCP("SOC Security Tools")


# =====================================================
# TOOL 1: CHECK IP REPUTATION
# =====================================================

@mcp.tool()
def check_ip_reputation(ip_address: str) -> dict:
    """Check the reputation of a public IP address."""

    try:
        ip = ipaddress.ip_address(ip_address)

        if not ip.is_global:
            return {
                "status": "skipped",
                "ip_address": ip_address,
                "message": "Only public IP addresses can be checked."
            }

        result = lookup_ip_reputation(ip_address)

        return {
            "status": "success",
            "ip_address": ip_address,
            "reputation": result
        }

    except ValueError:
        return {
            "status": "error",
            "message": "Invalid IP address."
        }

    except Exception as error:
        return {
            "status": "error",
            "message": str(error)
        }


# =====================================================
# TOOL 2: SEARCH SECURITY LOGS
# =====================================================

@mcp.tool()
def search_security_logs_tool(
    keyword: str,
    limit: int = 10
) -> dict:
    """Search security logs using a keyword."""

    try:
        return search_security_logs(keyword, limit)

    except Exception as error:
        return {
            "status": "error",
            "message": str(error)
        }


# =====================================================
# RESOURCE 1: SOC SECURITY GUIDE
# =====================================================

@mcp.resource("soc://knowledge/security-guide")
def get_security_guide() -> str:
    """Provide SOC security investigation guidelines."""

    return """
    SOC SECURITY INVESTIGATION GUIDE

    1. FAILED LOGIN ATTEMPTS
    - Check repeated authentication failures.
    - Identify the affected username.
    - Examine the source IP address.
    - Check whether a successful login followed failures.

    2. SUSPICIOUS NETWORK ACTIVITY
    - Examine unusual connection patterns.
    - Investigate unexpected port scanning.
    - Check available IP reputation information.

    3. ACCOUNT COMPROMISE
    - Review account activity.
    - Identify unusual login locations or times.
    - Preserve relevant security evidence.

    4. INCIDENT RESPONSE
    - Collect and verify evidence.
    - Assess the incident risk.
    - Document investigation findings.
    - Escalate serious incidents for human review.

    IMPORTANT:
    Do not automatically disable accounts or block IPs
    without appropriate authorization.
    """


# =====================================================
# PROMPT 1: SUSPICIOUS LOGIN INVESTIGATION
# =====================================================

@mcp.prompt()
def investigate_suspicious_login(
    username: str,
    source_ip: str
) -> str:
    """
    Generate reusable investigation instructions
    for suspicious login activity.
    """

    return f"""
    You are a professional SOC security analyst.

    Investigate the following suspicious login activity.

    ALERT DETAILS:
    Username: {username}
    Source IP: {source_ip}

    INVESTIGATION INSTRUCTIONS:

    1. Analyze the login activity.

    2. Identify possible signs of:
       - Brute-force attacks
       - Repeated failed login attempts
       - Unauthorized access
       - Account compromise

    3. Examine relevant security log evidence.

    4. Consider available threat intelligence information.

    5. Use the SOC security investigation guidelines.

    6. Clearly separate:
       - Observed facts
       - Potential threats
       - Unknown information

    7. Provide a risk assessment:
       LOW, MEDIUM, HIGH, or CRITICAL.

    8. Recommend appropriate investigation steps.

    IMPORTANT:
    - Do not invent evidence.
    - Do not assume an IP is malicious without evidence.
    - Do not automatically block IP addresses.
    - Recommend human review for consequential actions.

    Generate a structured security investigation summary.
    """


# =====================================================
# START MCP SERVER
# =====================================================

if __name__ == "__main__":
    mcp.run(transport="stdio")
