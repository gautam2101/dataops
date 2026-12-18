
import os
import requests

from requests.auth import HTTPBasicAuth


def get_airflow_data(
    endpoint: str,
    params=None,
    response_type="json"
):

    base_url = os.getenv(
        "AIRFLOW_BASE_URL",
        "http://127.0.0.1:8080"
    ).rstrip("/")

    username = os.getenv("AIRFLOW_USERNAME")
    password = os.getenv("AIRFLOW_PASSWORD")

    if not username or not password:
        raise RuntimeError(
            "Airflow credentials are not configured"
        )

    if endpoint != "/health" and not endpoint.startswith("/api/v1/"):
        raise ValueError("Invalid Airflow endpoint")

    if response_type not in ("json", "text"):
        raise ValueError("Invalid response type")

    headers = {
        "Accept": (
            "text/plain"
            if response_type == "text"
            else "application/json"
        )
    }

    response = requests.get(
        f"{base_url}{endpoint}",
        auth=HTTPBasicAuth(username, password),
        headers=headers,
        params=params,
        timeout=(5, 30),
        allow_redirects=False
    )

    response.raise_for_status()

    if response.status_code != 200:
        raise RuntimeError(
            "Unexpected Airflow response"
        )

    # Handle task log responses
    if response_type == "text":
        return response.text

    # Handle standard REST API responses
    return response.json()


def check_airflow_health():
    return get_airflow_data("/health")


def get_airflow_dags():
    return get_airflow_data("/api/v1/dags")
