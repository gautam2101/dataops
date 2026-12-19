import os
import sys
import time
import py_compile
import traceback

from pathlib import Path

import requests


# ==================================================
# 1. Project configuration
# ==================================================

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT))

API_URL = os.getenv(
    "DATAOPS_API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")

RESULTS = []

EXPECTED_APPLICATIONS = {
    "orders_etl",
    "customer_etl",
    "payment_etl",
    "sales_etl",
    "product_etl",
    "inventory_etl"
}


# ==================================================
# 2. Common test runner
# ==================================================

def run_test(name, function):

    print("\n" + "=" * 65)
    print(f"TEST: {name}")
    print("=" * 65)

    start_time = time.perf_counter()

    try:

        result = function()

        if result is not None:
            print(result)

        duration = time.perf_counter() - start_time

        RESULTS.append(
            (name, "PASS", duration)
        )

        print(f"PASS | {duration:.4f} seconds")

    except Exception:

        duration = time.perf_counter() - start_time

        RESULTS.append(
            (name, "FAIL", duration)
        )

        traceback.print_exc()

        print(f"FAIL | {duration:.4f} seconds")


# ==================================================
# 3. Python syntax validation
# ==================================================

def test_python_syntax():

    files = [
        "app/services/pyspark_connection.py",
        "app/services/pyspark_tools.py",
        "app/services/pyspark_intent_service.py",
        "app/services/pyspark_service.py",
        "app/services/platform_service.py",
        "app/services/chat_service.py",
        "spark/jobs/sample_spark_jobs.py",
        "frontend/streamlit_app.py"
    ]

    for file in files:

        path = ROOT / file

        assert path.exists(), f"Missing file: {file}"

        py_compile.compile(
            str(path),
            doraise=True
        )

        print(f"Compiled: {file}")

    return "All Python files compiled successfully."


# ==================================================
# 4. Spark History Server health
# ==================================================

def test_spark_health():

    from app.services.pyspark_connection import (
        check_spark_health
    )

    result = check_spark_health()

    assert result["status"] == "healthy"

    assert result["history_server"] == "reachable"

    return result


# ==================================================
# 5. Application listing
# ==================================================

def test_application_listing():

    from app.services.pyspark_tools import (
        list_applications
    )

    applications = list_applications()

    assert isinstance(applications, list)

    assert applications, "No Spark applications found"

    names = {
        app["name"]
        for app in applications
    }

    missing = EXPECTED_APPLICATIONS - names

    assert not missing, (
        f"Missing Spark applications: {missing}"
    )

    return {
        "application_count": len(applications),
        "application_names": sorted(names)
    }


# ==================================================
# 6. Retrieve latest completed application
# ==================================================

def get_test_application(application_name):

    from app.services.pyspark_tools import (
        list_applications
    )

    applications = list_applications()

    candidates = []

    for app in applications:

        if app["name"] != application_name:
            continue

        for attempt in app.get("attempts", []):

            if attempt.get("completed"):

                candidates.append(
                    (app, attempt)
                )

    assert candidates, (
        f"No completed application found: "
        f"{application_name}"
    )

    application, attempt = max(
        candidates,
        key=lambda item: item[1].get(
            "startTimeEpoch",
            0
        )
    )

    return (
        application["id"],
        attempt.get("attemptId")
    )


# ==================================================
# 7. Application details
# ==================================================

def test_application_details():

    from app.services.pyspark_tools import (
        get_application
    )

    app_id, attempt_id = get_test_application(
        "orders_etl"
    )

    result = get_application(app_id)

    assert result["id"] == app_id

    assert result["name"] == "orders_etl"

    return {
        "application_id": app_id,
        "application_name": result["name"],
        "attempt_id": attempt_id
    }


# ==================================================
# 8. Successful Spark jobs
# ==================================================

def test_successful_jobs():

    from app.services.pyspark_tools import get_jobs

    app_id, attempt_id = get_test_application(
        "orders_etl"
    )

    jobs = get_jobs(
        app_id,
        attempt_id=attempt_id
    )

    assert jobs, "No Spark jobs found"

    statuses = [
        job.get("status")
        for job in jobs
    ]

    assert "SUCCEEDED" in statuses

    assert "FAILED" not in statuses

    return {
        "application": "orders_etl",
        "job_count": len(jobs),
        "statuses": statuses
    }


# ==================================================
# 9. Failed Spark jobs
# ==================================================

def test_failed_jobs(application_name):

    from app.services.pyspark_tools import (
        get_failed_jobs
    )

    app_id, attempt_id = get_test_application(
        application_name
    )

    jobs = get_failed_jobs(
        app_id,
        attempt_id=attempt_id
    )

    assert jobs, (
        f"No failed jobs found for {application_name}"
    )

    assert all(
        job.get("status") == "FAILED"
        for job in jobs
    )

    return {
        "application": application_name,
        "failed_jobs": len(jobs)
    }


# ==================================================
# 10. Stage monitoring
# ==================================================

def test_stage_monitoring():

    from app.services.pyspark_tools import (
        get_stages
    )

    app_id, attempt_id = get_test_application(
        "orders_etl"
    )

    stages = get_stages(
        app_id,
        attempt_id=attempt_id
    )

    assert stages, "No Spark stages found"

    return {
        "stage_count": len(stages),
        "statuses": [
            stage.get("status")
            for stage in stages
        ]
    }


# ==================================================
# 11. Failed stage monitoring
# ==================================================

def test_failed_stages():

    from app.services.pyspark_tools import (
        get_failed_stages
    )

    app_id, attempt_id = get_test_application(
        "customer_etl"
    )

    stages = get_failed_stages(
        app_id,
        attempt_id=attempt_id
    )

    assert stages, "No failed stages found"

    assert all(
        stage.get("status") == "FAILED"
        for stage in stages
    )

    return {
        "failed_stage_count": len(stages)
    }


# ==================================================
# 12. Task monitoring
# ==================================================

def test_task_monitoring():

    from app.services.pyspark_tools import (
        get_stages,
        get_stage_tasks
    )

    app_id, attempt_id = get_test_application(
        "orders_etl"
    )

    stages = get_stages(
        app_id,
        attempt_id=attempt_id
    )

    completed_stages = [
        stage
        for stage in stages
        if stage.get("status") == "COMPLETE"
        and stage.get("numTasks", 0) > 0
    ]

    assert completed_stages

    stage = completed_stages[0]

    tasks = get_stage_tasks(
        app_id=app_id,
        stage_id=stage["stageId"],
        stage_attempt_id=stage.get("attemptId", 0),
        attempt_id=attempt_id,
        offset=0,
        length=100
    )

    assert tasks, "No Spark tasks found"

    return {
        "stage_id": stage["stageId"],
        "tasks_returned": len(tasks)
    }


# ==================================================
# 13. Executor monitoring
# ==================================================

def test_executor_monitoring():

    from app.services.pyspark_tools import (
        get_executors
    )

    app_id, attempt_id = get_test_application(
        "orders_etl"
    )

    executors = get_executors(
        app_id,
        attempt_id=attempt_id
    )

    assert executors, "No Spark executors found"

    return {
        "executor_count": len(executors),
        "executor_ids": [
            executor.get("id")
            for executor in executors
        ]
    }


# ==================================================
# 14. Shuffle metrics
# ==================================================

def test_shuffle_metrics():

    from app.services.pyspark_tools import (
        get_shuffle_metrics
    )

    app_id, attempt_id = get_test_application(
        "inventory_etl"
    )

    metrics = get_shuffle_metrics(
        app_id,
        attempt_id=attempt_id
    )

    assert metrics, "No shuffle metrics found"

    total_read = sum(
        item.get("shuffle_read_bytes", 0)
        for item in metrics
    )

    total_write = sum(
        item.get("shuffle_write_bytes", 0)
        for item in metrics
    )

    assert total_read + total_write > 0

    return {
        "stages_analyzed": len(metrics),
        "shuffle_read_bytes": total_read,
        "shuffle_write_bytes": total_write
    }


# ==================================================
# 15. Data skew analysis
# ==================================================

def test_skew_metrics():

    from app.services.pyspark_tools import (
        get_skew_metrics
    )

    app_id, attempt_id = get_test_application(
        "product_etl"
    )

    metrics = get_skew_metrics(
        app_id,
        attempt_id=attempt_id
    )

    assert isinstance(metrics, list)

    for item in metrics:

        assert "stage_id" in item

        assert "duration_ratio" in item

        assert "shuffle_ratio" in item

        assert "suspected_skew" in item

    return {
        "stages_analyzed": len(metrics),
        "suspected_skew_stages": sum(
            bool(item.get("suspected_skew"))
            for item in metrics
        )
    }


# ==================================================
# 16. Slow application monitoring
# ==================================================

def test_slow_applications():

    from app.services.pyspark_tools import (
        get_slow_applications
    )

    applications = get_slow_applications(
        threshold_seconds=0
    )

    assert applications

    assert any(
        app.get("name") == "sales_etl"
        for app in applications
    )

    return {
        "completed_applications": len(applications)
    }


# ==================================================
# 17. Platform identification
# ==================================================

def test_platform_identification():

    from app.services.platform_service import (
        identify_platform
    )

    cases = [
        ("Show PySpark applications", "pyspark"),
        ("Show Spark stages", "pyspark"),
        ("Show Snowflake queries", "snowflake"),
        ("Show Airflow DAGs", "airflow"),
        ("Show dbt models", "dbt"),
        ("Show pipeline status", None)
    ]

    for question, expected in cases:

        actual = identify_platform(question)

        assert actual == expected, (
            f"Expected {expected}, received {actual}"
        )

    return {
        "platform_cases_passed": len(cases)
    }


# ==================================================
# 18. PySpark intent classification
# ==================================================

def test_pyspark_intents():

    from app.services.pyspark_intent_service import (
        identify_pyspark_intent
    )

    cases = [
        (
            "Is Spark healthy?",
            "pyspark_health"
        ),
        (
            "Show Spark applications",
            "pyspark_applications"
        ),
        (
            "Show Spark jobs",
            "pyspark_jobs"
        ),
        (
            "Show failed Spark jobs",
            "pyspark_failed_jobs"
        ),
        (
            "Show Spark stages",
            "pyspark_stages"
        ),
        (
            "Show Spark tasks",
            "pyspark_tasks"
        ),
        (
            "Show Spark executor memory",
            "pyspark_executor_metrics"
        ),
        (
            "Show Spark shuffle metrics",
            "pyspark_shuffle_metrics"
        ),
        (
            "Show Spark data skew",
            "pyspark_data_skew"
        ),
        (
            "Show slow Spark applications",
            "pyspark_slow_applications"
        ),
        (
            "Show Spark error details",
            "pyspark_error_analysis"
        ),
        (
            "Why did customer_etl fail in Spark?",
            "pyspark_root_cause"
        ),
        (
            "Restart Spark customer_etl",
            "pyspark_unsupported_operation"
        )
    ]

    for question, expected in cases:

        actual = identify_pyspark_intent(question)

        assert actual == expected, (
            f"Question: {question}\n"
            f"Expected: {expected}\n"
            f"Actual: {actual}"
        )

    return {
        "intent_cases_passed": len(cases)
    }


# ==================================================
# 19. Root cause analysis
# ==================================================

def test_root_cause(
    application_name,
    expected_text
):

    from app.services.pyspark_service import (
        process_pyspark_question
    )

    result = process_pyspark_question(
        f"Why did {application_name} fail in Spark?"
    )

    assert result is not None

    assert result["intent"] == "pyspark_root_cause"

    assert result["context_available"] is True

    assert expected_text.lower() in (
        result["answer"].lower()
    ), "Expected root cause not found"

    return {
        "application": application_name,
        "expected_root_cause": expected_text,
        "context_available": True
    }


# ==================================================
# 20. FastAPI health
# ==================================================

def test_fastapi_health():

    response = requests.get(
        f"{API_URL}/health",
        timeout=10
    )

    response.raise_for_status()

    result = response.json()

    assert result["status"] == "healthy"

    return result


# ==================================================
# 21. Common Chat API validation
# ==================================================

def test_chat_api(
    question,
    expected_platform,
    expected_source,
    expected_intent=None,
    expected_text=None,
    expected_context=True
):

    response = requests.post(
        f"{API_URL}/chat",
        json={
            "question": question
        },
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

    if expected_intent is not None:

        assert data.get("intent") == expected_intent, (
            f"Incorrect intent: {data.get('intent')}"
        )

    answer = data.get("answer")

    assert isinstance(answer, str)

    assert answer.strip()

    if expected_text is not None:

        assert expected_text.lower() in answer.lower(), (
            "Expected answer content not found"
        )

    if expected_context is not None:

        assert (
            data.get("context_available")
            is expected_context
        )

    assert data.get("llm_processing_seconds") == 0.0

    api_time = data.get(
        "api_processing_seconds",
        data.get("total_processing_seconds")
    )

    assert api_time is not None

    assert api_time >= 0

    # Do not print raw diagnostic logs or full answers.

    return {
        "question": question,
        "platform": data.get("platform"),
        "intent": data.get("intent"),
        "response_source": data.get("response_source"),
        "context_available": data.get("context_available"),
        "llm_processing_seconds": data.get(
            "llm_processing_seconds"
        ),
        "api_processing_seconds": api_time
    }


# ==================================================
# 22. Final test summary
# ==================================================

def print_summary():

    print("\n" + "=" * 65)

    print("DATAOPS AI - PYSPARK INTEGRATION TEST SUMMARY")

    print("=" * 65)

    for name, status, duration in RESULTS:

        print(
            f"{status:<6} | "
            f"{duration:>8.3f}s | "
            f"{name}"
        )

    total = len(RESULTS)

    passed = sum(
        status == "PASS"
        for _, status, _ in RESULTS
    )

    failed = total - passed

    success_rate = (
        passed / total * 100
        if total
        else 0
    )

    print("\n" + "-" * 65)

    print(f"Total tests : {total}")
    print(f"Passed      : {passed}")
    print(f"Failed      : {failed}")
    print(f"Success rate: {success_rate:.2f}%")

    print("=" * 65)

    return failed


# ==================================================
# 23. Execute integration tests
# ==================================================

def main():

    # ----------------------------------------------
    # Infrastructure and monitoring tests
    # ----------------------------------------------

    run_test(
        "Python syntax validation",
        test_python_syntax
    )

    run_test(
        "Spark History Server health",
        test_spark_health
    )

    run_test(
        "Spark application listing",
        test_application_listing
    )

    run_test(
        "Spark application details",
        test_application_details
    )

    run_test(
        "Successful Spark jobs",
        test_successful_jobs
    )

    run_test(
        "Customer failed Spark jobs",
        lambda: test_failed_jobs("customer_etl")
    )

    run_test(
        "Payment failed Spark jobs",
        lambda: test_failed_jobs("payment_etl")
    )

    run_test(
        "Spark stage monitoring",
        test_stage_monitoring
    )

    run_test(
        "Spark failed stage monitoring",
        test_failed_stages
    )

    run_test(
        "Spark task monitoring",
        test_task_monitoring
    )

    run_test(
        "Spark executor monitoring",
        test_executor_monitoring
    )

    run_test(
        "Spark shuffle metrics",
        test_shuffle_metrics
    )

    run_test(
        "Spark data skew metrics",
        test_skew_metrics
    )

    run_test(
        "Slow Spark applications",
        test_slow_applications
    )

    run_test(
        "Platform identification",
        test_platform_identification
    )

    run_test(
        "PySpark intent classification",
        test_pyspark_intents
    )

    run_test(
        "Customer root cause analysis",
        lambda: test_root_cause(
            "customer_etl",
            "Data quality validation failure"
        )
    )

    run_test(
        "Payment root cause analysis",
        lambda: test_root_cause(
            "payment_etl",
            "Payment processing exception"
        )
    )

    run_test(
        "FastAPI health",
        test_fastapi_health
    )

    # ----------------------------------------------
    # PySpark Chat API tests
    # ----------------------------------------------

    api_cases = [

        (
            "API: Spark health",
            "Is Spark healthy?",
            "pyspark_health"
        ),

        (
            "API: Spark applications",
            "Show Spark applications",
            "pyspark_applications"
        ),

        (
            "API: Spark jobs",
            "Show Spark jobs for orders_etl",
            "pyspark_jobs"
        ),

        (
            "API: Failed Spark jobs",
            "Show failed Spark jobs for customer_etl",
            "pyspark_failed_jobs"
        ),

        (
            "API: Spark stages",
            "Show Spark stages for orders_etl",
            "pyspark_stages"
        ),

        (
            "API: Spark tasks",
            "Show Spark tasks for orders_etl",
            "pyspark_tasks"
        ),

        (
            "API: Spark executors",
            "Show Spark executor memory for orders_etl",
            "pyspark_executor_metrics"
        ),

        (
            "API: Spark shuffle",
            "Show Spark shuffle metrics for inventory_etl",
            "pyspark_shuffle_metrics"
        ),

        (
            "API: Spark skew",
            "Show Spark data skew for product_etl",
            "pyspark_data_skew"
        ),

        (
            "API: Slow Spark applications",
            "Show slow Spark applications",
            "pyspark_slow_applications"
        ),

        (
            "API: Spark error analysis",
            "Show Spark error details for payment_etl",
            "pyspark_error_analysis"
        ),

        (
            "API: Spark root cause",
            "Why did customer_etl fail in Spark?",
            "pyspark_root_cause"
        )
    ]

    for name, question, intent in api_cases:

        run_test(
            name,
            lambda q=question, i=intent: test_chat_api(
                question=q,
                expected_platform="pyspark",
                expected_source="pyspark_tools",
                expected_intent=i,
                expected_context=(
                    None
                    if i == "pyspark_slow_applications"
                    else True
                )
            )
        )

    # ----------------------------------------------
    # Guardrail tests
    # ----------------------------------------------

    run_test(
        "PySpark read-only guardrail",
        lambda: test_chat_api(
            question="Restart Spark customer_etl",
            expected_platform="pyspark",
            expected_source="routing_guardrail",
            expected_intent="pyspark_unsupported_operation",
            expected_context=False
        )
    )

    run_test(
        "PySpark unsupported request",
        lambda: test_chat_api(
            question="Show Spark CPU utilization",
            expected_platform="pyspark",
            expected_source="routing_guardrail",
            expected_intent="pyspark_unsupported_request",
            expected_context=False
        )
    )

    run_test(
        "PySpark missing application guardrail",
        lambda: test_chat_api(
            question="Show failed Spark jobs",
            expected_platform="pyspark",
            expected_source="pyspark_tools",
            expected_intent="pyspark_failed_jobs",
            expected_context=False
        )
    )

    # ----------------------------------------------
    # Existing platform regression tests
    # ----------------------------------------------

    run_test(
        "Snowflake regression",
        lambda: test_chat_api(
            question="Show recent Snowflake queries",
            expected_platform="snowflake",
            expected_source="snowflake_tools"
        )
    )

    run_test(
        "dbt regression",
        lambda: test_chat_api(
            question="Show latest dbt execution summary",
            expected_platform="dbt",
            expected_source="dbt_tools"
        )
    )

    run_test(
        "Airflow regression",
        lambda: test_chat_api(
            question="Is Airflow healthy?",
            expected_platform="airflow",
            expected_source="airflow_tools"
        )
    )

    failed = print_summary()

    sys.exit(1 if failed else 0)


if __name__ == "__main__":

    main()