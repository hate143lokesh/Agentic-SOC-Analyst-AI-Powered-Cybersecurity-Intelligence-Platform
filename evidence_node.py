from src.agents.state import SOCState


def evidence_correlation_node(state: SOCState):

    print("\n[EVIDENCE NODE] Correlating investigation evidence...")

    alert_analysis = state.get("alert_analysis", {})
    threat_intel = state.get("threat_intel", {})
    security_logs = state.get("security_logs", {})
    retrieved_contexts = state.get("retrieved_contexts", [])

    evidence = []

    # =========================================
    # 1. ALERT ANALYSIS EVIDENCE
    # =========================================

    if alert_analysis:

        evidence.append({
            "source": "alert_analysis",
            "finding": alert_analysis.get("observation"),
            "suspicious": alert_analysis.get("suspicious"),
            "type": "observed"
        })

    # =========================================
    # 2. THREAT INTELLIGENCE EVIDENCE
    # =========================================

    if threat_intel:

        evidence.append({
            "source": "threat_intelligence",
            "finding": threat_intel.get("reputation")
            or threat_intel.get("reason")
            or threat_intel.get("message")
            or threat_intel.get("status"),
            "type": "enrichment",
            "status": threat_intel.get("status")
        })

    # =========================================
    # 3. SECURITY LOG EVIDENCE FROM MCP
    # =========================================

    if security_logs:

        log_results = security_logs.get("results", [])

        for index, log in enumerate(log_results, start=1):

            evidence.append({
                "source": "security_logs",
                "log_number": index,
                "finding": log,
                "type": "observed"
            })

        print(
            f"[EVIDENCE NODE] Found "
            f"{len(log_results)} security log records."
        )

    # =========================================
    # 4. RAG DOCUMENT EVIDENCE
    # =========================================

    for index, context in enumerate(retrieved_contexts, start=1):

        evidence.append({
            "source": "rag_document",
            "document_number": index,
            "finding": context,
            "type": "reference"
        })

    # =========================================
    # FINAL RESULT
    # =========================================

    print(
        f"[EVIDENCE NODE] Collected "
        f"{len(evidence)} evidence items."
    )

    return {
        "evidence": evidence,
        "status": "evidence_correlation_completed"
    }