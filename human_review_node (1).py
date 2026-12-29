
from langgraph.types import interrupt
from src.agents.state import SOCState


def human_review_node(state: SOCState):

    print("\n[HUMAN REVIEW NODE] Waiting for analyst approval...")

    risk = state.get("risk_assessment", {})
    alert = state.get("alert", {})

    decision = interrupt({
        "message": "High-risk incident requires analyst review.",
        "risk_level": risk.get("risk_level"),
        "risk_score": risk.get("risk_score"),
        "alert": alert,
        "options": ["approve", "reject"]
    })

    if isinstance(decision, str):
        decision = decision.lower().strip()
    else:
        decision = ""

    if decision not in ["approve", "reject"]:
        raise ValueError("Invalid decision. Use approve or reject.")

    print(f"[HUMAN REVIEW NODE] Analyst decision: {decision}")

    return {
        "human_review_decision": decision,
        "status": (
            "human_approved" if decision == "approve"
            else "human_rejected"
        )
    }
