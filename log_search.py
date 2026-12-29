import json
from pathlib import Path


# Path to security logs
LOG_FILE = Path("data/security_logs.json")


def search_security_logs(keyword: str, limit: int = 10) -> dict:
    """
    Search security logs using a keyword.

    Returns matching log entries.
    """

    if not keyword or not keyword.strip():
        return {
            "status": "error",
            "message": "Search keyword cannot be empty."
        }

    if limit < 1 or limit > 100:
        return {
            "status": "error",
            "message": "Limit must be between 1 and 100."
        }

    if not LOG_FILE.exists():
        return {
            "status": "error",
            "message": "Security log file not found."
        }

    try:
        with open(LOG_FILE, "r", encoding="utf-8") as file:
            logs = json.load(file)

        if not isinstance(logs, list):
            return {
                "status": "error",
                "message": "Security log file must contain a JSON list."
            }

        matches = []

        for log in logs:
            searchable_text = json.dumps(log).lower()

            if keyword.lower() in searchable_text:
                matches.append(log)

            if len(matches) >= limit:
                break

        return {
            "status": "success",
            "keyword": keyword,
            "total_matches": len(matches),
            "results": matches
        }

    except (OSError, json.JSONDecodeError) as error:
        return {
            "status": "error",
            "message": str(error)
        }