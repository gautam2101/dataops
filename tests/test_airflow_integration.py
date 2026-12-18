
import sys
import time
import requests
import py_compile
import traceback

from pathlib import Path


# ==================================================
# 1. Project configuration
# ==================================================

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT))

API_URL = "http://127.0.0.1:8000"

RESULTS = []

EXPECTED_DAGS = {
    "orders_etl",
    "customer_etl",
    "payment_etl"
}


# ==================================================
# 2. Common test runner
# ==================================================

def run_test(name, function):

    print("\n" + "=" * 65)
    print(f"TEST: {name}")
    print("=" * 65)

    start = time.perf_counter()

    try:

        result = function()

        duration = round(
            time.perf_counter() - start, 3
        )

        print(result)
        print(f"PASS | {duration} seconds")

        RESULTS.append((name, "PASS", duration))

    except Exception:

        duration = round(
            time.perf_counter() - start, 3
        )

        traceback.print_exc()

        print(f"FAIL | {duration} seconds")

        RESULTS.append((name, "FAIL", duration))


# ==================================================
# 3. Syntax validation
# ==================================================

def test_syntax():

    files = [
        "app/services/airflow_connection.py",
        "app/services/airflow_tools.py",
        "app/services/airflow_intent_service.py",
        "app/services/airflow_service.py",
        "app/services/chat_service.py",
        "frontend/streamlit_app.py"
    ]

    for file in files:

        py_compile.compile(
            str(ROOT / file),
            doraise=True
        )

        print(f"Compiled: {file}")

    return "All six Python files compiled successfully."


# ==================================================
# 4. Airflow connection
# ==================================================

def test_airflow_health():

    from app.services.airflow_connection import (
        check_airflow_health
    )

    health = check_airflow_health()

    assert health["scheduler"]["status"] == "healthy"
    assert health["metadatabase"]["status"] == "healthy"

    return health


# ==================================================
# 5. DAG listing
# ==================================================

def test_dag_listing():

    from app.services.airflow_tools import list_dags

    dags = list_dags()

    dag_ids = {
        dag["dag_id"] for dag in dags
    }

    assert EXPECTED_DAGS.issubset(dag_ids), (
        f"Missing DAGs: {EXPECTED_DAGS - dag_ids}"
    )

    return dags


# ==================================================
# 6. Execution history
# ==================================================

def test_execution_history():

    from app.services.airflow_tools import get_dag_runs

    runs = get_dag_runs()

    assert runs, "No DAG runs found"

    return [
        {
            "dag": run["dag_id"],
            "state": run["state"],
            "run_id": run["dag_run_id"]
        }
        for run in runs
    ]


# ==================================================
# 7. Validate expected DAG states
# ==================================================

def test_dag_state(dag_id, expected_state):

    from app.services.airflow_tools import get_dag_runs

    runs = get_dag_runs(
        dag_id=dag_id,
        limit=1
    )

    assert runs, f"No runs found for {dag_id}"

    actual_state = runs[0]["state"]

    assert actual_state == expected_state, (
        f"Expected {expected_state}, got {actual_state}"
    )

    return {
        "dag": dag_id,
        "state": actual_state
    }


# ==================================================
# 8. Failed DAG monitoring
# ==================================================

def test_failed_runs():

    from app.services.airflow_tools import (
        get_failed_dag_runs
    )

    runs = get_failed_dag_runs()

    failed_dags = {
        run["dag_id"] for run in runs
    }

    expected = {
        "customer_etl",
        "payment_etl"
    }

    assert expected.issubset(failed_dags)

    return list(failed_dags)


# ==================================================
# 9. Task-level monitoring
# ==================================================

def test_failed_task(dag_id, expected_task):

    from app.services.airflow_tools import (
        get_dag_runs,
        get_task_instances
    )

    runs = get_dag_runs(
        dag_id=dag_id,
        limit=1,
        state="failed"
    )

    assert runs, "No failed DAG run found"

    run_id = runs[0]["dag_run_id"]

    tasks = get_task_instances(
        dag_id,
        run_id
    )

    failed_tasks = [
        task["task_id"]
        for task in tasks
        if task.get("state") == "failed"
    ]

    assert expected_task in failed_tasks, (
        f"Expected failed task: {expected_task}"
    )

    return [
        {
            "task": task["task_id"],
            "state": task.get("state"),
            "try_number": task.get("try_number"),
            "duration": task.get("duration")
        }
        for task in tasks
    ]


# ==================================================
# 10. Task log retrieval
# ==================================================

def test_task_logs():

    from app.services.airflow_tools import (
        get_dag_runs,
        get_task_instances,
        get_task_logs
    )

    from app.services.airflow_service import (
        sanitize_logs
    )

    runs = get_dag_runs(
        dag_id="customer_etl",
        limit=1,
        state="failed"
    )

    assert runs, "No failed customer_etl run"

    run_id = runs[0]["dag_run_id"]

    tasks = get_task_instances(
        "customer_etl",
        run_id
    )

    failed = next(
        task for task in tasks
        if task.get("state") == "failed"
    )

    try_number = max(
        1,
        int(failed.get("try_number") or 1)
    )

    logs = get_task_logs(
        "customer_etl",
        run_id,
        failed["task_id"],
        try_number
    )

    log_text = sanitize_logs(logs)

    assert "customer_id contains null" in log_text.lower(), (
        "Expected data quality error not found in logs"
    )

    return "Expected customer_id validation error found."


# ==================================================
# 11. Slow DAG detection
# ==================================================

def test_slow_runs():

    from app.services.airflow_tools import (
        get_slow_dag_runs
    )

    runs = get_slow_dag_runs(
        threshold_seconds=0
    )

    assert runs, "No completed runs found"

    assert all(
        run["duration_seconds"] >= 0
        for run in runs
    )

    return runs


# ==================================================
# 12. Intent identification
# ==================================================

def test_intents():

    from app.services.airflow_intent_service import (
        identify_airflow_intent
    )

    cases = {
        "Is Airflow healthy?":
            "airflow_health",

        "Show all Airflow DAGs":
            "airflow_list_dags",

        "Show failed Airflow pipelines":
            "airflow_failed_runs",

        "Show recent Airflow DAG runs":
            "airflow_dag_runs",

        "Show slow Airflow pipelines":
            "airflow_slow_runs",

        "Why did customer_etl fail in Airflow?":
            "airflow_root_cause",

        "Show Airflow task logs for customer_etl":
            "airflow_task_logs",

        "Show Airflow task retries for customer_etl":
            "airflow_retries",

        "Show Airflow tasks for customer_etl":
            "airflow_task_status"
    }

    errors = []

    for question, expected in cases.items():

        actual = identify_airflow_intent(question)

        print(f"{question} -> {actual}")

        if actual != expected:
            errors.append(
                f"Expected {expected}, got {actual}"
            )

    assert not errors, errors

    return "All nine intent cases passed."


# ==================================================
# 13. Root cause analysis
# ==================================================

def test_rca(dag_id, expected_evidence):

    from app.services.airflow_service import (
        process_airflow_question
    )

    result = process_airflow_question(
        f"Why did {dag_id} fail in Airflow?"
    )

    assert result is not None

    assert result["intent"] == "airflow_root_cause"

    assert result["context_available"] is True

    answer = result["answer"]

    assert expected_evidence.lower() in answer.lower(), (
        f"Expected evidence missing: {expected_evidence}"
    )

    return answer


# ==================================================
# 14. FastAPI health
# ==================================================

def test_fastapi_health():

    response = requests.get(
        f"{API_URL}/health",
        timeout=10
    )

    response.raise_for_status()

    return response.json()


# ==================================================
# 15. End-to-end chat API
# ==================================================

def test_chat_api(
    question,
    expected_platform,
    expected_source,
    expected_intent=None,
    expected_text=None
):

    response = requests.post(
        f"{API_URL}/chat",
        json={"question": question},
        timeout=(5, 300)
    )

    response.raise_for_status()

    data = response.json()

    assert data.get("platform") == expected_platform, (
        f"Incorrect platform: {data.get('platform')}"
    )

    assert data.get("response_source") == expected_source, (
        f"Incorrect source: {data.get('response_source')}"
    )

    if expected_intent:

        assert data.get("intent") == expected_intent, (
            f"Incorrect intent: {data.get('intent')}"
        )

    if expected_text:

        assert expected_text.lower() in data["answer"].lower(), (
            f"Expected response text missing: {expected_text}"
        )

    assert data.get("llm_processing_seconds") == 0.0

    assert data.get("answer"), "Empty response"

    return {
        "question": question,
        "platform": data.get("platform"),
        "intent": data.get("intent"),
        "response_source": data.get("response_source"),
        "context_available": data.get("context_available"),
        "answer": data.get("answer"),
        "llm_processing_seconds": data.get(
            "llm_processing_seconds"
        ),
        "api_processing_seconds": data.get(
            "api_processing_seconds"
        )
    }


# ==================================================
# 16. Execute all tests
# ==================================================

if __name__ == "__main__":

    run_test("Python syntax", test_syntax)

    run_test("Airflow health", test_airflow_health)

    run_test("DAG listing", test_dag_listing)

    run_test("Execution history", test_execution_history)

    run_test(
        "Orders ETL state",
        lambda: test_dag_state(
            "orders_etl", "success"
        )
    )

    run_test(
        "Customer ETL state",
        lambda: test_dag_state(
            "customer_etl", "failed"
        )
    )

    run_test(
        "Payment ETL state",
        lambda: test_dag_state(
            "payment_etl", "failed"
        )
    )

    run_test("Failed DAG monitoring", test_failed_runs)

    run_test(
        "Customer failed task",
        lambda: test_failed_task(
            "customer_etl", "transform"
        )
    )

    run_test(
        "Payment failed task",
        lambda: test_failed_task(
            "payment_etl", "load"
        )
    )

    run_test("Task log retrieval", test_task_logs)

    run_test("Slow DAG monitoring", test_slow_runs)

    run_test("Intent identification", test_intents)

    run_test(
        "Customer root cause analysis",
        lambda: test_rca(
            "customer_etl",
            "Data quality validation failure"
        )
    )

    run_test(
        "Payment root cause analysis",
        lambda: test_rca(
            "payment_etl",
            "Timeout detected"
        )
    )

    run_test("FastAPI health", test_fastapi_health)

    # End-to-end Airflow API tests

    api_cases = [
        (
            "Is Airflow healthy?",
            "airflow_health",
            "healthy"
        ),
        (
            "Show all Airflow DAGs",
            "airflow_list_dags",
            "orders_etl"
        ),
        (
            "Show failed Airflow pipelines",
            "airflow_failed_runs",
            "customer_etl"
        ),
        (
            "Show recent Airflow DAG runs",
            "airflow_dag_runs",
            "orders_etl"
        ),
        (
            "Show slow Airflow pipelines",
            "airflow_slow_runs",
            "Threshold"
        ),
        (
            "Why did customer_etl fail in Airflow?",
            "airflow_root_cause",
            "Data quality validation failure"
        ),
        (
            "Why did payment_etl fail in Airflow?",
            "airflow_root_cause",
            "Timeout detected"
        ),
        (
            "Show Airflow task logs for customer_etl",
            "airflow_task_logs",
            "customer_id contains NULL"
        ),
        (
            "Show Airflow task retries for customer_etl",
            "airflow_retries",
            "Reported try number"
        ),
        (
            "Show Airflow tasks for customer_etl",
            "airflow_task_status",
            "transform"
        )
    ]

    for question, intent, expected_text in api_cases:

        run_test(
            f"API: {intent}",
            lambda q=question, i=intent, e=expected_text:
                test_chat_api(
                    q,
                    "airflow",
                    "airflow_tools",
                    i,
                    e
                )
        )

    # Unsupported request guardrail

    run_test(
        "Airflow unsupported request guardrail",
        lambda: test_chat_api(
            "Show Airflow CPU utilization",
            "airflow",
            "routing_guardrail",
            "airflow_unsupported_request"
        )
    )

    # Regression tests

    run_test(
        "Snowflake routing regression",
        lambda: test_chat_api(
            "Show recent Snowflake queries",
            "snowflake",
            "snowflake_tools"
        )
    )

    run_test(
        "dbt routing regression",
        lambda: test_chat_api(
            "Show latest dbt execution summary",
            "dbt",
            "dbt_tools"
        )
    )

    # ==============================================
    # 17. Final test summary
    # ==============================================

    passed = sum(
        status == "PASS"
        for _, status, _ in RESULTS
    )

    failed = sum(
        status == "FAIL"
        for _, status, _ in RESULTS
    )

    print("\n" + "=" * 65)
    print("DATAOPS AI - INTEGRATION TEST SUMMARY")
    print("=" * 65)

    for name, status, duration in RESULTS:

        print(
            f"{status:<6} | "
            f"{duration:>8.3f}s | {name}"
        )

    print("-" * 65)
    print(f"Total tests : {len(RESULTS)}")
    print(f"Passed      : {passed}")
    print(f"Failed      : {failed}")

    print(
        f"Success rate: "
        f"{passed / len(RESULTS) * 100:.2f}%"
    )

    print("=" * 65)

    sys.exit(1 if failed else 0)
