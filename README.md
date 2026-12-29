# 🛡️ Agentic SOC Analyst – AI-Powered Cybersecurity Intelligence Platform

An AI-powered Security Operations Center (SOC) investigation platform that uses **Agentic AI, Retrieval-Augmented Generation (RAG), LangGraph, and Model Context Protocol (MCP)** to analyze security alerts, gather threat intelligence, correlate evidence, assess risks, and generate structured incident reports.

## 🚀 Project Overview

Traditional security monitoring systems often require security analysts to manually investigate alerts, search security logs, check threat intelligence, and correlate evidence.

The **Agentic SOC Analyst** automates important parts of this investigation process using an AI-driven workflow.

The platform receives security alerts, analyzes them, retrieves relevant cybersecurity knowledge, gathers security evidence through MCP tools, calculates risk scores, and generates investigation reports.

It also supports human review for high-risk incidents.

## ✨ Key Features

- **Agentic AI Workflow:** Uses LangGraph to orchestrate multiple investigation stages.
- **Security Alert Analysis:** Analyzes incoming security alerts and extracts relevant information.
- **Threat Intelligence Integration:** Uses AbuseIPDB to check public IP reputation.
- **MCP Integration:** Provides standardized access to security tools for IP reputation checks and security log searches.
- **RAG-Based Security Knowledge:** Retrieves relevant cybersecurity guidance and MITRE ATT&CK information.
- **Hybrid Retrieval:** Combines semantic search and BM25 keyword retrieval.
- **Evidence Correlation:** Combines alert details, threat intelligence, security logs, and retrieved knowledge.
- **Risk Assessment:** Calculates risk scores and classifies incidents as LOW, MEDIUM, HIGH, or CRITICAL.
- **Human-in-the-Loop:** Routes high-risk investigations for human review.
- **Incident Report Generation:** Generates structured AI-powered investigation reports.
- **REST API:** Exposes investigation functionality through FastAPI.
- **Interactive Dashboard:** Uses Streamlit to submit alerts and view investigation results.
- **Investigation History:** Stores investigation records in SQLite.

## 🏗️ System Architecture

```text
                 Security Alert
                       |
                       v
                Streamlit Dashboard
                       |
                       v
                  FastAPI Backend
                       |
                       v
                LangGraph Workflow
                       |
          +------------+------------+
          |            |            |
          v            v            v
     Alert Analysis  MCP Tools    RAG Retrieval
          |            |            |
          |       +----+----+       |
          |       |         |       |
          |       v         v       |
          |   IP Reputation  Log Search
          |   (AbuseIPDB)    (MCP)
          |       |         |       |
          +-------+---------+-------+
                       |
                       v
               Evidence Correlation
                       |
                       v
                 Risk Assessment
                       |
                       v
               Conditional Routing
                       |
                +------+------+
                |             |
                v             v
           Human Review   Incident Report
                |             |
                +------+------+
                       |
                       v
                SQLite Database
                       |
                       v
                Streamlit Dashboard
```

## 🧰 Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| LangChain | LLM integration and RAG components |
| LangGraph | Agentic workflow orchestration |
| Groq API | LLM-based response generation |
| Sentence Transformers | Local text embeddings |
| Qdrant | Vector database |
| BM25 | Keyword-based retrieval |
| Cross-Encoder | Document reranking |
| RAGAS | RAG evaluation |
| MCP Python SDK | Standardized security tool integration |
| AbuseIPDB | IP reputation intelligence |
| FastAPI | Backend REST API |
| Streamlit | Interactive frontend |
| SQLite | Investigation and checkpoint storage |

## 🔄 Investigation Workflow

1. **Alert Ingestion:** Receives security alert information such as source IP, event type, and username.
2. **Alert Analysis:** Analyzes the alert and identifies potentially suspicious activity.
3. **Threat Intelligence:** Checks public IP reputation using AbuseIPDB through MCP tools.
4. **Security Log Search:** Searches relevant security logs using MCP.
5. **RAG Retrieval:** Retrieves relevant cybersecurity documentation and investigation guidance.
6. **Evidence Correlation:** Combines collected evidence to build an investigation context.
7. **Risk Assessment:** Calculates a risk score and determines the risk level.
8. **Conditional Routing:** Routes high-risk incidents for human review.
9. **Incident Reporting:** Generates a structured report containing investigation findings and recommendations.

## 📁 Project Structure

```text
agentic-soc-analyst/
│
├── data/
│   ├── documents/
│   ├── logs/
│   ├── soc_checkpoints.sqlite
│   └── soc_api.sqlite
│
├── src/
│   ├── agents/
│   │   ├── alert_node.py
│   │   ├── mcp_security_tools_node.py
│   │   ├── evidence_node.py
│   │   ├── risk_node.py
│   │   └── ...
│   │
│   ├── api/
│   │   ├── __init__.py
│   │   └── main.py
│   │
│   ├── frontend/
│   │   ├── __init__.py
│   │   └── app.py
│   │
│   ├── graph/
│   │   └── workflow.py
│   │
│   ├── mcp_server/
│   │   └── server.py
│   │
│   └── ingestion/
│
├── tests/
├── test_soc_graph.py
├── test_mcp_client.py
├── README.md
└── requirements.txt
```

*Note: The structure above represents the main project components; adjust filenames to match the actual repository.*

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd agentic-soc-analyst
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root and configure the API credentials required by your implementation.

```env
GROQ_API_KEY=your_groq_api_key
ABUSEIPDB_API_KEY=your_abuseipdb_api_key
```

Use the exact variable names expected by your source code. Never commit your `.env` file or expose API keys on GitHub.

### 5. Start the FastAPI backend

```bash
uvicorn src.api.main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### 6. Start the Streamlit dashboard

Open another terminal, activate the virtual environment, and run:

```bash
streamlit run src/frontend/app.py
```

Dashboard URL:

```text
http://localhost:8501
```

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API information |
| GET | `/health` | Backend health check |
| POST | `/api/investigations` | Start a security investigation |
| GET | `/api/investigations` | Retrieve investigation history |
| GET | `/api/investigations/{id}` | Retrieve a specific investigation |

### Example API Request

**POST** `/api/investigations`

```json
{
  "alert": {
    "source_ip": "192.168.1.100",
    "event_type": "failed_login",
    "username": "admin"
  }
}
```

## 📊 Risk Classification

The system uses a risk scoring mechanism to categorize security investigations.

| Risk Score | Risk Level |
|---|---|
| 0–29 | LOW |
| 30–59 | MEDIUM |
| 60–79 | HIGH |
| 80–100 | CRITICAL |

High and critical risk investigations are routed for human review.

## 🧪 Testing

Run the existing workflow test:

```bash
python test_soc_graph.py
```

Test the MCP client:

```bash
python test_mcp_client.py
```

Evaluate RAG performance using the configured RAGAS evaluation workflow.

## 🔐 Security Considerations

- Public IP reputation checks are skipped for private or non-public IP addresses.
- API credentials should be stored in environment variables.
- Security logs should contain synthetic data or data you are authorized to access.
- Human review is required for high-risk investigations.
- The platform provides investigation recommendations; it does not automatically block accounts or execute destructive security actions.

## 🎯 Project Objectives

This project demonstrates practical implementation of:

- Agentic AI and workflow orchestration.
- Retrieval-Augmented Generation (RAG).
- Hybrid information retrieval.
- Model Context Protocol (MCP).
- Threat intelligence integration.
- Evidence-based security analysis.
- Risk assessment and conditional routing.
- Human-in-the-loop AI systems.
- REST API development and interactive dashboards.

## 🚧 Future Enhancements

- Improve RAG retrieval quality and evaluation.
- Add support for additional threat intelligence sources.
- Improve incident report visualization.
- Add authentication and role-based access control.
- Expand security log correlation capabilities.
- Add more comprehensive automated testing.

## 👨‍💻 Author

**Lokesh Hate**

- LinkedIn: [Add Your LinkedIn Profile](YOUR_LINKEDIN_URL)
- GitHub: [Add Your GitHub Profile](YOUR_GITHUB_PROFILE_URL)

---

⭐ If you find this project interesting, consider giving the repository a star!
