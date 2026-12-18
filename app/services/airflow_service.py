
import re
import json

from app.services.airflow_connection import (
    check_airflow_health
)

from app.services.airflow_tools import (
    list_dags,
    get_dag_runs,
    get_failed_dag_runs,
    get_task_instances,
    get_task_logs,
    get_slow_dag_runs
)

from app.services.airflow_intent_service import (
    identify_airflow_intent,
    extract_dag_id
)


def build_response(intent, answer, context_available=True):

    return {
        "intent": intent,
        "answer": answer,
        "context_available": context_available
    }


def sanitize_logs(logs):

    text = logs if isinstance(logs, str) else json.dumps(logs)

    text = re.sub(
        r"(?i)(password|passwd|token|api_key|secret)"
        r"([\"']?\s*[:=]\s*[\"']?)[^\s,;\"']+",
        r"\1\2[REDACTED]",
        text
    )

    return text


def analyze_error(log_text):

    text = log_text.lower()

    if "customer_id contains null" in text:
        return {
            "root_cause": "Data quality validation failure",
            "evidence": "NULL values detected in customer_id",
            "recommendation": (
                "Validate customer_id before transformation. "
                "Quarantine invalid records and correct source data."
            ),
            "prevention": (
                "Implement NOT NULL checks and data quality alerts."
            )
        }

    if "outofmemory" in text or "out of memory" in text:
        return {
            "root_cause": "Possible memory exhaustion",
            "evidence": "Memory-related error detected",
            "recommendation": (
                "Investigate memory utilization, data skew "
                "and partition sizes before increasing resources."
            ),
            "prevention": (
                "Configure memory monitoring and resource alerts."
            )
        }

    if "timeout" in text or "timed out" in text:
        return {
            "root_cause": "Timeout detected",
            "evidence": "Timeout-related error in task logs",
            "recommendation": (
                "Check database connectivity, query duration, "
                "connection pool and network availability."
            ),
            "prevention": (
                "Configure timeout monitoring and controlled retries."
            )
        }

    if "permission denied" in text:
        return {
            "root_cause": "Possible access permission issue",
            "evidence": "Permission denied error detected",
            "recommendation": (
                "Verify service account permissions "
                "and resource access policies."
            ),
            "prevention": (
                "Validate required permissions before deployment."
            )
        }

    return {
        "root_cause": "Not confirmed",
        "evidence": "No supported error pattern identified",
        "recommendation": (
            "Investigate complete task logs and upstream dependencies."
        ),
        "prevention": (
            "Improve structured logging and failure monitoring."
        )
    }


def format_runs(runs):

    if not runs:
        return "No matching DAG runs were found."

    lines = []

    for run in runs:

        lines.append(
            f"- {run['dag_id']} | "
            f"State: {run['state']} | "
            f"Run ID: {run['dag_run_id']} | "
            f"Start: {run.get('start_date')} | "
            f"End: {run.get('end_date')}"
        )

    return "\n".join(lines)


def process_airflow_question(question: str):

    intent = identify_airflow_intent(question)

    if intent is None:
        return None

    # 1. Health monitoring
    if intent == "airflow_health":

        health = check_airflow_health()

        answer = (
            "**Airflow Health Status**\n\n"
            f"- Scheduler: "
            f"{health.get('scheduler', {}).get('status')}\n"
            f"- Metadata database: "
            f"{health.get('metadatabase', {}).get('status')}\n"
        )

        return build_response(intent, answer)

    dags = list_dags()

    dag_id = extract_dag_id(question, dags)

    # 2. List DAGs
    if intent == "airflow_list_dags":

        if not dags:
            return build_response(
                intent,
                "No DAGs were found."
            )

        lines = ["**Airflow DAGs**", ""]

        for dag in dags:

            lines.append(
                f"- {dag['dag_id']} | "
                f"Active: {dag['is_active']} | "
                f"Paused: {dag['is_paused']} | "
                f"Import errors: {dag['has_import_errors']}"
            )

        return build_response(intent, "\n".join(lines))

    # 3. Failed DAG runs
    if intent == "airflow_failed_runs":

        runs = (
            get_dag_runs(dag_id, state="failed")
            if dag_id
            else get_failed_dag_runs()
        )

        answer = (
            "**Failed Airflow DAG Runs**\n\n"
            + format_runs(runs)
        )

        return build_response(intent, answer)

    # 4. Execution history
    if intent == "airflow_dag_runs":

        runs = get_dag_runs(dag_id or "~")

        answer = (
            "**Airflow Execution History**\n\n"
            + format_runs(runs)
        )

        return build_response(intent, answer)

    # 5. Slow DAG runs
    if intent == "airflow_slow_runs":

        threshold = 60

        runs = get_slow_dag_runs(
            threshold_seconds=threshold
        )

        if dag_id:
            runs = [
                run for run in runs
                if run["dag_id"] == dag_id
            ]

        lines = [
            "**Slow Airflow DAG Runs**",
            f"Threshold: {threshold} seconds",
            ""
        ]

        for run in runs:

            lines.append(
                f"- {run['dag_id']} | "
                f"{run['duration_seconds']} seconds | "
                f"State: {run['state']}"
            )

        if not runs:
            lines.append("No matching slow runs found.")

        return build_response(intent, "\n".join(lines))

    # Remaining operations require a specific DAG
    if not dag_id:

        return build_response(
            intent,
            "Please specify one valid Airflow DAG name.",
            False
        )

    # RCA investigates the latest failed run.
    # Other operations inspect the latest run.
    state = (
        "failed"
        if intent == "airflow_root_cause"
        else None
    )

    runs = get_dag_runs(
        dag_id=dag_id,
        limit=1,
        state=state
    )

    if not runs:

        return build_response(
            intent,
            f"No matching execution history found for {dag_id}.",
            False
        )

    run = runs[0]

    dag_run_id = run["dag_run_id"]

    tasks = get_task_instances(
        dag_id,
        dag_run_id
    )

    # 6. Task status and retries
    if intent in (
        "airflow_task_status",
        "airflow_retries"
    ):

        lines = [
            f"**Task Information: {dag_id}**",
            f"Run ID: {dag_run_id}",
            ""
        ]

        for task in tasks:

            lines.append(
                f"- {task['task_id']} | "
                f"State: {task.get('state')} | "
                f"Reported try number: "
                f"{task.get('try_number')} | "
                f"Duration: {task.get('duration')} seconds"
            )

        return build_response(intent, "\n".join(lines))

    failed_tasks = [
        task for task in tasks
        if task.get("state") == "failed"
    ]

    # 7. Failed task logs and RCA
    if intent in (
        "airflow_root_cause",
        "airflow_task_logs"
    ):

        if not failed_tasks:

            return build_response(
                intent,
                f"No failed tasks found in the selected run of {dag_id}."
            )

        lines = [
            f"**Airflow Investigation: {dag_id}**",
            f"Run ID: {dag_run_id}",
            f"Run state: {run['state']}",
            ""
        ]

        for task in failed_tasks:

            task_id = task["task_id"]

            # Airflow 2.x reports the next try number
            # for a task that is no longer running.
            try_number = max(
                1,
                int(task.get("try_number") or 1)
            )

            try:

                logs = get_task_logs(
                    dag_id,
                    dag_run_id,
                    task_id,
                    try_number
                )

                log_text = sanitize_logs(logs)

            except Exception:

                lines.append(
                    f"**Failed task:** {task_id}\n"
                    "Task logs could not be retrieved. "
                    "Root cause cannot be confirmed.\n"
                )

                continue

            lines.append(f"**Failed task:** {task_id}")

            if intent == "airflow_task_logs":

                lines.append(log_text[-4000:])

            else:

                analysis = analyze_error(log_text)

                lines.extend([
                    f"- Likely root cause: "
                    f"{analysis['root_cause']}",

                    f"- Evidence: "
                    f"{analysis['evidence']}",

                    f"- Recommended solution: "
                    f"{analysis['recommendation']}",

                    f"- Prevention: "
                    f"{analysis['prevention']}"
                ])

            lines.append("")

        return build_response(
            intent,
            "\n".join(lines)
        )

    return None
