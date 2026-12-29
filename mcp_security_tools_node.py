import asyncio
import json
import ipaddress

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from src.agents.state import SOCState


# =====================================================
# MCP SERVER CONFIGURATION
# =====================================================

server_params = StdioServerParameters(
    command="python",
    args=["-m", "src.mcp_server.server"],
    env=None
)


# =====================================================
# EXTRACT MCP TOOL RESPONSE
# =====================================================

def extract_tool_result(result):

    if result.isError:
        raise RuntimeError("MCP tool returned an error.")

    for item in result.content:

        if hasattr(item, "text"):

            try:
                return json.loads(item.text)

            except json.JSONDecodeError:
                return {
                    "status": "success",
                    "result": item.text
                }

    return {
        "status": "error",
        "message": "No readable response received from MCP tool."
    }


# =====================================================
# ASYNC MCP COMMUNICATION
# =====================================================

async def execute_mcp_tools(source_ip, search_keyword):

    results = {
        "threat_intel": {},
        "security_logs": {}
    }

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            print("[MCP NODE] Connected to MCP server.")

            # -----------------------------------------
            # TOOL 1: IP REPUTATION
            # -----------------------------------------

            if source_ip:

                try:
                    ipaddress.ip_address(source_ip)

                    ip_result = await session.call_tool(
                        "check_ip_reputation",
                        arguments={
                            "ip_address": source_ip
                        }
                    )

                    results["threat_intel"] = extract_tool_result(
                        ip_result
                    )

                    print("[MCP NODE] IP reputation retrieved.")

                except ValueError:

                    results["threat_intel"] = {
                        "status": "invalid_ip",
                        "ip_address": source_ip,
                        "reason": "Invalid IP address format."
                    }

                except Exception as error:

                    results["threat_intel"] = {
                        "status": "error",
                        "ip_address": source_ip,
                        "reason": str(error)
                    }

            else:

                results["threat_intel"] = {
                    "status": "skipped",
                    "reason": "No source IP found."
                }

            # -----------------------------------------
            # TOOL 2: SECURITY LOG SEARCH
            # -----------------------------------------

            try:

                log_result = await session.call_tool(
                    "search_security_logs_tool",
                    arguments={
                        "keyword": search_keyword,
                        "limit": 10
                    }
                )

                results["security_logs"] = extract_tool_result(
                    log_result
                )

                print("[MCP NODE] Security logs retrieved.")

            except Exception as error:

                results["security_logs"] = {
                    "status": "error",
                    "keyword": search_keyword,
                    "reason": str(error)
                }

    return results


# =====================================================
# LANGGRAPH MCP NODE
# =====================================================

def mcp_security_tools_node(state: SOCState):

    print("\n[MCP SECURITY NODE] Starting investigation...")

    alert = state.get("alert", {})

    source_ip = alert.get("source_ip")

    # Choose a useful keyword for searching security logs.
    search_keyword = (
        alert.get("event_type")
        or alert.get("event")
        or "failed_login"
    )

    try:

        results = asyncio.run(
            execute_mcp_tools(
                source_ip=source_ip,
                search_keyword=search_keyword
            )
        )

        return {
            "threat_intel": results["threat_intel"],
            "security_logs": results["security_logs"],
            "status": "mcp_security_tools_completed"
        }

    except Exception as error:

        print(f"[MCP SECURITY NODE] Error: {error}")

        return {
            "threat_intel": {
                "status": "error",
                "reason": str(error)
            },
            "security_logs": {
                "status": "error",
                "reason": str(error)
            },
            "errors": state.get("errors", []) + [
                f"MCP integration error: {error}"
            ],
            "status": "mcp_security_tools_failed"
        }