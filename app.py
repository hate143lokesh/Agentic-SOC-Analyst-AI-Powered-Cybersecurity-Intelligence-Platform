
import requests
import streamlit as st
import pandas as pd

from datetime import datetime


# ==================================================
# CONFIGURATION
# ==================================================

API_BASE_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Agentic SOC Analyst",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# CUSTOM CSS
# ==================================================

st.markdown("""
<style>

.main {
    background-color: #0e1117;
}

[data-testid="stSidebar"] {
    background-color: #151923;
}

.metric-card {
    background-color: #1c2333;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #30384b;
}

.report-box {
    background-color: #1c2333;
    padding: 20px;
    border-radius: 12px;
    border-left: 4px solid #3b82f6;
}

.status-success {
    color: #22c55e;
    font-weight: bold;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# SESSION STATE
# ==================================================

if "investigation_result" not in st.session_state:
    st.session_state.investigation_result = None

if "selected_investigation_id" not in st.session_state:
    st.session_state.selected_investigation_id = None


# ==================================================
# API FUNCTIONS
# ==================================================

def check_api_health():

    try:

        response = requests.get(
            f"{API_BASE_URL}/health",
            timeout=5
        )

        if response.status_code == 200:
            return response.json()

        return None

    except requests.RequestException:
        return None


def start_investigation(alert):

    try:

        response = requests.post(
            f"{API_BASE_URL}/api/investigations",
            json={"alert": alert},
            timeout=300
        )

        if response.status_code == 201:
            return response.json()

        try:
            error_detail = response.json()
        except ValueError:
            error_detail = response.text

        st.error(f"API Error: {error_detail}")

        return None

    except requests.Timeout:

        st.error(
            "Investigation timed out. Check the FastAPI terminal "
            "to see whether the workflow is still running."
        )

        return None

    except requests.RequestException as error:

        st.error(f"Could not connect to FastAPI: {error}")

        return None


def get_all_investigations():

    try:

        response = requests.get(
            f"{API_BASE_URL}/api/investigations",
            params={"limit": 100},
            timeout=10
        )

        if response.status_code == 200:
            return response.json().get("investigations", [])

        return []

    except requests.RequestException:
        return []


def get_single_investigation(investigation_id):

    try:

        response = requests.get(
            f"{API_BASE_URL}/api/investigations/{investigation_id}",
            timeout=10
        )

        if response.status_code == 200:
            return response.json()

        return None

    except requests.RequestException:
        return None


# ==================================================
# HELPER FUNCTIONS
# ==================================================

def get_risk_color(risk_level):

    colors = {
        "LOW": "🟢",
        "MEDIUM": "🟡",
        "HIGH": "🟠",
        "CRITICAL": "🔴"
    }

    return colors.get(
        str(risk_level).upper(),
        "⚪"
    )


def safe_value(data, key, default="Not available"):

    if not isinstance(data, dict):
        return default

    return data.get(key, default)


def render_json_section(title, data):

    with st.expander(title):

        st.json(data)


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    st.title("🛡️ SOC Analyst")

    st.caption("AI-Powered Security Intelligence Platform")

    st.divider()

    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "New Investigation",
            "Investigation History"
        ]
    )

    st.divider()

    st.subheader("Backend Status")

    health = check_api_health()

    if health:

        st.success("FastAPI Connected")

        st.caption(
            f"Database: {health.get('database', 'Unknown')}"
        )

        st.caption(
            f"Workflow: {health.get('workflow', 'Unknown')}"
        )

    else:

        st.error("FastAPI Disconnected")

    st.divider()

    st.caption("Powered by LangGraph • RAG • MCP • FastAPI")


# ==================================================
# PAGE 1: DASHBOARD
# ==================================================

if page == "Dashboard":

    st.title("🛡️ Security Operations Dashboard")

    st.write(
        "Monitor AI-powered security investigations "
        "and cybersecurity incidents."
    )

    investigations = get_all_investigations()

    total = len(investigations)

    high_risk = sum(
        1 for item in investigations
        if str(item.get("status", "")).upper()
        in ["HIGH", "CRITICAL"]
    )

    medium_risk = sum(
        1 for item in investigations
        if str(item.get("status", "")).upper() == "MEDIUM"
    )

    low_risk = sum(
        1 for item in investigations
        if str(item.get("status", "")).upper() == "LOW"
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Investigations", total)

    col2.metric("High / Critical", high_risk)

    col3.metric("Medium Risk", medium_risk)

    col4.metric("Low Risk", low_risk)

    st.divider()

    st.subheader("Recent Investigations")

    if investigations:

        df = pd.DataFrame(investigations)

        display_columns = [
            "investigation_id",
            "status",
            "created_at"
        ]

        st.dataframe(
            df[display_columns],
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No investigations found. Start a new investigation."
        )

    st.divider()

    st.subheader("System Architecture")

    st.markdown("""
    ```text
    Security Alert
          |
          v
    FastAPI Backend
          |
          v
    LangGraph Workflow
          |
          +---- Alert Analysis
          |
          +---- MCP Security Tools
          |
          +---- RAG Retrieval
          |
          +---- Evidence Correlation
          |
          +---- Risk Assessment
          |
          +---- Human Review (when required)
          |
          v
    Incident Report
          |
          v
    SQLite Database
          |
          v
    Streamlit Dashboard
    ```
    """)


# ==================================================
# PAGE 2: NEW INVESTIGATION
# ==================================================

elif page == "New Investigation":

    st.title("🔍 Start Security Investigation")

    st.write(
        "Submit a security alert to the AI investigation workflow."
    )

    with st.form("investigation_form"):

        st.subheader("Security Alert Details")

        source_ip = st.text_input(
            "Source IP Address",
            placeholder="192.168.1.100"
        )

        event_type = st.selectbox(
            "Event Type",
            [
                "failed_login",
                "multiple_failed_logins",
                "successful_login",
                "suspicious_login",
                "malware_detected",
                "port_scan",
                "privilege_escalation",
                "other"
            ]
        )

        username = st.text_input(
            "Username",
            placeholder="admin"
        )

        hostname = st.text_input(
            "Hostname (Optional)",
            placeholder="WORKSTATION-01"
        )

        description = st.text_area(
            "Alert Description (Optional)",
            placeholder="Describe the security event..."
        )

        submitted = st.form_submit_button(
            "🚀 Investigate Alert",
            use_container_width=True
        )

    if submitted:

        if not source_ip.strip():

            st.error("Source IP address is required.")

        elif not username.strip():

            st.error("Username is required.")

        else:

            alert = {
                "source_ip": source_ip.strip(),
                "event_type": event_type,
                "username": username.strip(),
                "hostname": hostname.strip(),
                "description": description.strip(),
                "timestamp": datetime.now().isoformat()
            }

            with st.spinner(
                "AI agents are investigating the security alert..."
            ):

                result = start_investigation(alert)

            if result:

                st.session_state.investigation_result = result

                st.session_state.selected_investigation_id = (
                    result.get("investigation_id")
                )

                st.success("Investigation completed successfully!")

    # Display latest investigation result

    result = st.session_state.investigation_result

    if result:

        st.divider()

        st.subheader("Investigation Result")

        st.write(
            f"Investigation ID: `{result.get('investigation_id')}`"
        )

        st.write(
            f"Status: **{result.get('status', 'Unknown')}**"
        )

        graph_result = result.get("result", {})

        if isinstance(graph_result, dict):

            risk_data = graph_result.get("risk_assessment", {})

            if not isinstance(risk_data, dict):
                risk_data = {}

            risk_level = risk_data.get(
                "risk_level",
                graph_result.get("risk_level", "Unknown")
            )

            risk_score = risk_data.get(
                "risk_score",
                graph_result.get("risk_score", "N/A")
            )

            col1, col2 = st.columns(2)

            col1.metric(
                "Risk Level",
                f"{get_risk_color(risk_level)} {risk_level}"
            )

            col2.metric(
                "Risk Score",
                risk_score
            )

            st.subheader("Incident Report")

            report = (
                graph_result.get("incident_report")
                or graph_result.get("report")
            )

            if report:

                if isinstance(report, str):
                    st.markdown(report)
                else:
                    st.json(report)

            else:

                st.info(
                    "Incident report was not found in the response."
                )

            st.subheader("Investigation Evidence")

            evidence = graph_result.get("evidence", [])

            if evidence:
                st.json(evidence)
            else:
                st.info("No evidence available.")

            with st.expander("View Complete Workflow Output"):

                st.json(graph_result)


# ==================================================
# PAGE 3: INVESTIGATION HISTORY
# ==================================================

elif page == "Investigation History":

    st.title("📋 Investigation History")

    st.write(
        "View and inspect previously completed SOC investigations."
    )

    if st.button("🔄 Refresh History"):

        st.rerun()

    investigations = get_all_investigations()

    if investigations:

        for index, investigation in enumerate(investigations):

            investigation_id = investigation.get(
                "investigation_id"
            )

            status = investigation.get(
                "status",
                "Unknown"
            )

            alert = investigation.get("alert", {})

            with st.expander(
                f"{get_risk_color(status)} {status} | "
                f"{alert.get('username', 'Unknown User')} | "
                f"{alert.get('source_ip', 'Unknown IP')}"
            ):

                st.write(
                    f"**Investigation ID:** {investigation_id}"
                )

                st.write(
                    f"**Event Type:** "
                    f"{alert.get('event_type', 'Unknown')}"
                )

                st.write(
                    f"**Created At:** "
                    f"{investigation.get('created_at')}"
                )

                if st.button(
                    "View Full Report",
                    key=f"view_{index}"
                ):

                    details = get_single_investigation(
                        investigation_id
                    )

                    if details:

                        st.session_state[
                            f"details_{investigation_id}"
                        ] = details

                    else:

                        st.error(
                            "Could not retrieve investigation details."
                        )

                saved_details = st.session_state.get(
                    f"details_{investigation_id}"
                )

                if saved_details:

                    full_result = saved_details.get("result")

                    st.json(full_result)

    else:

        st.info("No investigation history available yet.")

