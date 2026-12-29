import os
import sqlite3

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver

from src.agents.state import SOCState

from src.agents.alert_node import alert_node
from src.agents.mcp_security_tools_node import mcp_security_tools_node
from src.agents.rag_node import rag_retrieval_node
from src.agents.evidence_node import evidence_correlation_node
from src.agents.risk_node import risk_assessment_node
from src.agents.report_node import incident_report_node
from src.agents.human_review_node import human_review_node


# Keep the SQLite connection alive while the graph is in use.
_checkpoint_connection = None


# =====================================================
# CONDITIONAL ROUTING
# =====================================================

def route_by_risk(state: SOCState):

    risk_level = state.get(
        "risk_assessment", {}
    ).get("risk_level", "UNKNOWN")

    print(f"\n[ROUTER] Evaluating risk level: {risk_level}")

    if risk_level in ["HIGH", "CRITICAL"]:

        print("[ROUTER] Sending incident to Human Review.")

        return "human_review"

    print("[ROUTER] Sending incident directly to Incident Report.")

    return "incident_report"


# =====================================================
# CREATE SOC GRAPH
# =====================================================

def create_soc_graph():

    global _checkpoint_connection

    # Create data directory
    os.makedirs("data", exist_ok=True)

    # Connect to SQLite checkpoint database
    if _checkpoint_connection is None:

        _checkpoint_connection = sqlite3.connect(
            "data/soc_checkpoints.sqlite",
            check_same_thread=False
        )

    # Initialize checkpointer
    checkpointer = SqliteSaver(_checkpoint_connection)
    checkpointer.setup()

    workflow = StateGraph(SOCState)

    # =========================================
    # REGISTER NODES
    # =========================================

    workflow.add_node("alert_analyzer", alert_node)

    # MCP replaces the previous direct threat-intel node
    workflow.add_node(
        "mcp_security_tools",
        mcp_security_tools_node
    )

    workflow.add_node("rag_retrieval", rag_retrieval_node)

    workflow.add_node(
        "evidence_correlation",
        evidence_correlation_node
    )

    workflow.add_node(
        "risk_assessment",
        risk_assessment_node
    )

    workflow.add_node("human_review", human_review_node)

    workflow.add_node("incident_report", incident_report_node)

    # =========================================
    # DEFINE EXECUTION ORDER
    # =========================================

    workflow.add_edge(START, "alert_analyzer")

    workflow.add_edge(
        "alert_analyzer",
        "mcp_security_tools"
    )

    workflow.add_edge(
        "mcp_security_tools",
        "rag_retrieval"
    )

    workflow.add_edge(
        "rag_retrieval",
        "evidence_correlation"
    )

    workflow.add_edge(
        "evidence_correlation",
        "risk_assessment"
    )

    # =========================================
    # CONDITIONAL ROUTING
    # =========================================

    workflow.add_conditional_edges(
        "risk_assessment",
        route_by_risk,
        {
            "human_review": "human_review",
            "incident_report": "incident_report"
        }
    )

    workflow.add_edge(
        "human_review",
        "incident_report"
    )

    workflow.add_edge(
        "incident_report",
        END
    )

    # =========================================
    # COMPILE GRAPH
    # =========================================

    return workflow.compile(
        checkpointer=checkpointer
    )