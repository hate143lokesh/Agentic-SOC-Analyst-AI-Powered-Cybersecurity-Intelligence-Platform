import os
import requests


def check_ip_reputation(ip_address: str):

    api_key = os.getenv("ABUSEIPDB_API_KEY")

    if not api_key:
        raise ValueError("ABUSEIPDB_API_KEY missing in .env")

    url = "https://api.abuseipdb.com/api/v2/check"

    headers = {
        "Key": api_key,
        "Accept": "application/json"
    }

    params = {
        "ipAddress": ip_address,
        "maxAgeInDays": 90
    }

    response = requests.get(
        url,
        headers=headers,
        params=params,
        timeout=15
    )

    response.raise_for_status()

    return response.json()["data"]
