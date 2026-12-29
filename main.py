
import json
import sqlite3
import uuid

from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from src.graph.workflow import create_soc_graph


# --------------------------------------------------
# DATABASE CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

DATABASE_PATH = DATA_DIR / "soc_api.sqlite"


def get_db_connection():
    connection = sqlite3.connect(DATABASE_PATH, timeout=30)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_db_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS investigations (
                investigation_id TEXT PRIMARY KEY,
                alert TEXT NOT NULL,
                result TEXT,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        connection.commit()


# --------------------------------------------------
# REQUEST MODEL
# --------------------------------------------------

class InvestigationRequest(BaseModel):
    alert: dict[str, Any] = Field(
        ...,
        description="Security alert information"
    )


# --------------------------------------------------
# APPLICATION LIFESPAN
# --------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    print("[API] Database initialized.")
    yield
    print("[API] FastAPI shutting down.")


# --------------------------------------------------
# FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="Agentic SOC Analyst API",
    description="AI-powered cybersecurity investigation platform using LangGraph, RAG and MCP.",
    version="1.0.0",
    lifespan=lifespan
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8501",
        "http://127.0.0.1:8501"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Initialize existing LangGraph workflow
soc_graph = create_soc_graph()


# --------------------------------------------------
# ROOT ENDPOINT
# --------------------------------------------------

@app.get("/")
def root():
    return {
        "message": "Agentic SOC Analyst API is running.",
        "project": "Agentic SOC Analyst",
        "version": "1.0.0",
        "docs": "/docs"
    }


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/health")
def health_check():
    try:
        with get_db_connection() as connection:
            connection.execute("SELECT 1")

        return {
            "status": "healthy",
            "database": "connected",
            "workflow": "initialized"
        }

    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        )


# --------------------------------------------------
# START INVESTIGATION
# --------------------------------------------------

@app.post("/api/investigations", status_code=201)
def start_investigation(request: InvestigationRequest):

    alert = request.alert

    if not alert:
        raise HTTPException(
            status_code=400,
            detail="Alert information cannot be empty."
        )

    event_type = alert.get("event_type")

    if not isinstance(event_type, str) or not event_type.strip():
        raise HTTPException(
            status_code=400,
            detail="A valid event_type is required."
        )

    investigation_id = str(uuid.uuid4())

    created_at = datetime.now(timezone.utc).isoformat()

    initial_state = {
        "alert": alert,
        "status": "investigation_started",
        "errors": []
    }

    config = {
        "configurable": {
            "thread_id": investigation_id
        }
    }

    try:
        print(f"\n[API] Starting investigation: {investigation_id}")

        # Execute LangGraph workflow
        result = soc_graph.invoke(
            initial_state,
            config=config
        )

        serialized_result = json.dumps(
            result,
            default=str
        )

        investigation_status = result.get(
            "status",
            "unknown"
        )

        # Save investigation in SQLite
        with get_db_connection() as connection:
            connection.execute(
                """
                INSERT INTO investigations (
                    investigation_id,
                    alert,
                    result,
                    status,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    investigation_id,
                    json.dumps(alert),
                    serialized_result,
                    investigation_status,
                    created_at
                )
            )
            connection.commit()

        print(f"[API] Investigation completed: {investigation_id}")

        return {
            "investigation_id": investigation_id,
            "status": investigation_status,
            "created_at": created_at,
            "result": result
        }

    except Exception as error:

        print(f"[API] Investigation failed: {error}")

        with get_db_connection() as connection:
            connection.execute(
                """
                INSERT INTO investigations (
                    investigation_id,
                    alert,
                    result,
                    status,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    investigation_id,
                    json.dumps(alert),
                    json.dumps({"error": str(error)}),
                    "failed",
                    created_at
                )
            )
            connection.commit()

        raise HTTPException(
            status_code=500,
            detail={
                "investigation_id": investigation_id,
                "message": "SOC investigation failed.",
                "error": str(error)
            }
        )


# --------------------------------------------------
# GET ALL INVESTIGATIONS
# --------------------------------------------------

@app.get("/api/investigations")
def get_investigations(
    limit: int = Query(default=20, ge=1, le=100)
):

    with get_db_connection() as connection:
        rows = connection.execute(
            """
            SELECT
                investigation_id,
                alert,
                status,
                created_at
            FROM investigations
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()

    investigations = []

    for row in rows:
        investigations.append({
            "investigation_id": row["investigation_id"],
            "alert": json.loads(row["alert"]),
            "status": row["status"],
            "created_at": row["created_at"]
        })

    return {
        "total": len(investigations),
        "investigations": investigations
    }


# --------------------------------------------------
# GET SINGLE INVESTIGATION
# --------------------------------------------------

@app.get("/api/investigations/{investigation_id}")
def get_investigation(investigation_id: str):

    with get_db_connection() as connection:
        row = connection.execute(
            """
            SELECT *
            FROM investigations
            WHERE investigation_id = ?
            """,
            (investigation_id,)
        ).fetchone()

    if row is None:
        raise HTTPException(
            status_code=404,
            detail="Investigation not found."
        )

    return {
        "investigation_id": row["investigation_id"],
        "alert": json.loads(row["alert"]),
        "status": row["status"],
        "created_at": row["created_at"],
        "result": json.loads(row["result"]) if row["result"] else None
    }
