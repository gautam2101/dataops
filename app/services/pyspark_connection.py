import os
import requests


def get_spark_data(endpoint: str, params=None):

    base_url = os.getenv(
        "SPARK_HISTORY_URL",
        "http://127.0.0.1:18080"
    ).rstrip("/")

    if not endpoint.startswith("/api/v1/"):
        raise ValueError("Invalid Spark API endpoint")

    if ".." in endpoint:
        raise ValueError("Invalid endpoint path")

    response = requests.get(
        f"{base_url}{endpoint}",
        params=params,
        headers={"Accept": "application/json"},
        timeout=(5, 30),
        allow_redirects=False
    )

    response.raise_for_status()

    if response.status_code != 200:
        raise RuntimeError("Unexpected Spark API response")

    return response.json()


def check_spark_health():

    applications = get_spark_data(
        "/api/v1/applications",
        params={"limit": 1}
    )

    return {
        "status": "healthy",
        "history_server": "reachable",
        "applications_available": bool(applications)
    }