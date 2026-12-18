
from datetime import datetime
from urllib.parse import quote

from app.services.airflow_connection import get_airflow_data


def list_dags():
    result = get_airflow_data(
        "/api/v1/dags",
        params={"limit": 100}
    )

    return [
        {
            "dag_id": dag["dag_id"],
            "is_active": dag["is_active"],
            "is_paused": dag["is_paused"],
            "owners": dag["owners"],
            "has_import_errors": dag["has_import_errors"]
        }
        for dag in result.get("dags", [])
    ]


def get_dag_runs(dag_id="~", limit=20, state=None):

    params = {
        "limit": limit,
        "order_by": "-execution_date"
    }

    if state:
        params["state"] = state

    result = get_airflow_data(
        f"/api/v1/dags/{quote(dag_id, safe='')}/dagRuns",
        params=params
    )

    return result.get("dag_runs", [])


def get_failed_dag_runs(limit=20):
    return get_dag_runs(
        dag_id="~",
        limit=limit,
        state="failed"
    )


def get_task_instances(dag_id, dag_run_id):

    dag_id = quote(dag_id, safe="")
    dag_run_id = quote(dag_run_id, safe="")

    result = get_airflow_data(
        f"/api/v1/dags/{dag_id}/dagRuns/"
        f"{dag_run_id}/taskInstances",
        params={"limit": 100}
    )

    return result.get("task_instances", [])



def get_task_logs(
    dag_id,
    dag_run_id,
    task_id,
    try_number=1
):

    dag_id = quote(dag_id, safe="")
    dag_run_id = quote(dag_run_id, safe="")
    task_id = quote(task_id, safe="")

    return get_airflow_data(
        f"/api/v1/dags/{dag_id}/dagRuns/"
        f"{dag_run_id}/taskInstances/"
        f"{task_id}/logs/{int(try_number)}",
        params={"full_content": "true"},
        response_type="text"
    )


def get_slow_dag_runs(threshold_seconds=60, limit=100):

    runs = get_dag_runs(limit=limit)
    slow_runs = []

    for run in runs:

        start = run.get("start_date")
        end = run.get("end_date")

        if not start or not end:
            continue

        start_time = datetime.fromisoformat(
            start.replace("Z", "+00:00")
        )

        end_time = datetime.fromisoformat(
            end.replace("Z", "+00:00")
        )

        duration = (end_time - start_time).total_seconds()

        if duration >= threshold_seconds:
            slow_runs.append({
                "dag_id": run["dag_id"],
                "dag_run_id": run["dag_run_id"],
                "state": run["state"],
                "duration_seconds": round(duration, 2)
            })

    return sorted(
        slow_runs,
        key=lambda run: run["duration_seconds"],
        reverse=True
    )
