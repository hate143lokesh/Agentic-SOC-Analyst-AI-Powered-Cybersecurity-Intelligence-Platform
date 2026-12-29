
from src.agents.state import SOCState


def alert_node(state: SOCState):

    print("\n[ALERT NODE] Analyzing security alert...")

    # Get original alert
    alert = state.get("alert", {})

    # Extract alert information
    source_ip = alert.get("source_ip", "Unknown")
    event_type = alert.get("event_type", "Unknown")
    username = alert.get("username", "Unknown")

    # Basic alert analysis
    analysis = {

        "source_ip": source_ip,

        "event_type": event_type,

        "username": username,

        "suspicious": (
            event_type == "multiple_failed_logins"
        ),

        "observation": (
            "Multiple failed login attempts detected."
            if event_type == "multiple_failed_logins"
            else "No matching suspicious login pattern detected."
        )
    }

    print("[ALERT NODE] Analysis completed.")

    # Return updated state
    return {

        "alert_analysis": analysis,

        "status": "alert_analysis_completed"
    }
