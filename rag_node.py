from src.agents.state import SOCState
from src.rag.retrieval_pipeline import retrieve_context


def rag_retrieval_node(state: SOCState):

    print("\n[RAG NODE] Retrieving cybersecurity knowledge...")

    alert = state.get("alert", {})
    analysis = state.get("alert_analysis", {})
    threat_intel = state.get("threat_intel", {})

    # Build a query using the alert information
    query = f"""
    Investigate the following cybersecurity incident.

    Event Type: {alert.get('event_type', 'Unknown')}
    Source IP: {alert.get('source_ip', 'Unknown')}
    Username: {alert.get('username', 'Unknown')}

    Suspicious Activity: {analysis.get('suspicious', 'Unknown')}
    Observation: {analysis.get('observation', 'Unknown')}

    Threat Intelligence Status: {threat_intel.get('status', 'Unknown')}

    Find relevant cybersecurity attack techniques,
    investigation procedures, detection methods,
    and recommended mitigation steps.
    """

    try:
        # Retrieve and rerank relevant documents
        results = retrieve_context(
            query=query,
            top_n=3
        )

        # Extract document content
        contexts = [
            result["content"]
            for result in results
        ]

        print(f"[RAG NODE] Retrieved {len(contexts)} documents.")

        return {
            "retrieved_contexts": contexts,
            "evidence": results,
            "status": "rag_retrieval_completed"
        }

    except Exception as error:

        print(f"[RAG NODE] Error: {error}")

        return {
            "retrieved_contexts": [],
            "evidence": [],
            "errors": state.get("errors", []) + [
                f"RAG retrieval error: {error}"
            ],
            "status": "rag_retrieval_failed"
        }