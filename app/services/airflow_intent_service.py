
import re


def identify_airflow_intent(question: str):

    question = question.lower()

    # 1. Health check
    if re.search(
        r"\b(health|healthy|heartbeat)\b", question
    ):
        return "airflow_health"

    # 2. Root cause analysis
    if re.search(
        r"\b(why|root cause|rca|diagnose|troubleshoot)\b",
        question
    ):
        return "airflow_root_cause"

    # 3. Task logs
    if re.search(r"\blogs?\b", question):
        return "airflow_task_logs"

    # 4. Retry information
    if re.search(r"\b(retry|retries|retried)\b", question):
        return "airflow_retries"

    # 5. Slow pipelines
    if re.search(
        r"\b(slow|longest|duration|latency)\b",
        question
    ):
        return "airflow_slow_runs"

    # 6. Failed pipelines
    if re.search(
        r"\b(failed|failure|failures)\b", question
    ):
        return "airflow_failed_runs"

    # 7. Task status
    if re.search(r"\btasks?\b", question):
        return "airflow_task_status"

    # 8. Execution history
    if re.search(
        r"\b(history|runs?|execution|latest|recent)\b",
        question
    ):
        return "airflow_dag_runs"

    # 9. DAG listing
    if re.search(r"\b(dags?|pipelines?)\b", question):
        return "airflow_list_dags"

    return None


def extract_dag_id(question: str, available_dags: list):

    matches = []

    for dag in available_dags:

        dag_id = dag["dag_id"]

        pattern = (
            r"(?<![\w.-])"
            + re.escape(dag_id)
            + r"(?![\w.-])"
        )

        if re.search(pattern, question, re.IGNORECASE):
            matches.append(dag_id)

    if len(matches) == 1:
        return matches[0]

    return None
