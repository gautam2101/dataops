import re

from app.services.pyspark_connection import (
    check_spark_health
)

from app.services.pyspark_tools import (
    list_applications,
    get_jobs,
    get_stages,
    get_executors,
    get_stage_tasks,
    get_failed_jobs,
    get_failed_stages,
    get_slow_applications,
    get_shuffle_metrics,
    get_skew_metrics
)

from app.services.pyspark_intent_service import (
    identify_pyspark_intent,
    extract_spark_application
)


def build_response(
    intent,
    answer,
    context_available=True
):

    return {
        "intent": intent,
        "answer": answer,
        "context_available": context_available
    }


def sanitize_error(message):

    message = str(message or "")

    message = re.sub(
        r"(?i)(password|passwd|token|api_key|secret)"
        r"\s*[:=]\s*[^\s,;]+",
        r"\1=[REDACTED]",
        message
    )

    return message[:2000]


def format_bytes(value):

    return f"{(value or 0) / (1024 ** 2):.2f} MB"


def analyze_error(error):

    text = error.lower()

    if (
        "outofmemory" in text
        or "out of memory" in text
    ):
        return {
            "root_cause": "Possible memory exhaustion",
            "solution": (
                "Check executor and driver memory, "
                "partition sizes, spill metrics and "
                "unnecessary caching."
            ),
            "prevention": (
                "Monitor memory pressure and tune "
                "partition sizes and resource allocation."
            )
        }

    if (
        "customer_id contains null" in text
        or "data quality failure" in text
    ):
        return {
            "root_cause": "Data quality validation failure",
            "solution": (
                "Validate mandatory fields and quarantine "
                "invalid records before transformation."
            ),
            "prevention": (
                "Implement schema validation, NOT NULL "
                "checks and data quality alerts."
            )
        }

    if "payment processing failure" in text:

        return {
            "root_cause": "Payment processing exception",
            "solution": (
                "Inspect the failing transformation "
                "and validate payment records."
            ),
            "prevention": (
                "Add validation and transformation "
                "regression tests."
            )
        }

    if "fetchfailed" in text or "fetch failed" in text:

        return {
            "root_cause": "Shuffle fetch failure",
            "solution": (
                "Check executor availability, shuffle "
                "storage and network connectivity."
            ),
            "prevention": (
                "Monitor executor losses, disk usage "
                "and shuffle failures."
            )
        }

    if "timeout" in text or "timed out" in text:

        return {
            "root_cause": "Timeout detected",
            "solution": (
                "Inspect slow stages, external connections "
                "and task execution duration."
            ),
            "prevention": (
                "Configure latency alerts and appropriate "
                "timeout and retry policies."
            )
        }

    if "permission denied" in text:

        return {
            "root_cause": "Possible access permission issue",
            "solution": (
                "Verify service account permissions "
                "and source or destination access."
            ),
            "prevention": (
                "Validate least-privilege permissions "
                "before deployment."
            )
        }

    return {
        "root_cause": "Root cause not confirmed",
        "solution": (
            "Inspect failed tasks, stage metrics "
            "and driver or executor logs."
        ),
        "prevention": (
            "Enable centralized logging and "
            "failure monitoring."
        )
    }


def collect_failure_evidence(app_id, attempt_id):

    evidence = []

    for stage in get_failed_stages(
        app_id, attempt_id
    ):

        reason = stage.get("failureReason")

        if reason:

            evidence.append({
                "stage_id": stage["stageId"],
                "error": sanitize_error(reason)
            })

        tasks = get_stage_tasks(
            app_id,
            stage["stageId"],
            stage.get("attemptId", 0),
            attempt_id
        )

        for task in tasks:

            if task.get("errorMessage"):

                evidence.append({
                    "stage_id": stage["stageId"],
                    "task_id": task.get("taskId"),
                    "error": sanitize_error(
                        task["errorMessage"]
                    )
                })

    return evidence


def process_pyspark_question(question: str):

    intent = identify_pyspark_intent(question)

    if intent is None:
        return None

    if intent == "pyspark_unsupported_operation":

        return build_response(
            intent,
            "DataOps AI supports read-only Spark "
            "monitoring. Operational changes are disabled.",
            False
        )

    if intent == "pyspark_health":

        health = check_spark_health()

        return build_response(
            intent,
            "**Spark History Server Health**\n\n"
            f"- Status: {health['status']}\n"
            f"- History Server: {health['history_server']}\n"
            f"- Applications available: "
            f"{health['applications_available']}"
        )

    applications = list_applications()

    if intent == "pyspark_applications":

        lines = ["**Spark Applications**"]

        for app in applications:

            lines.append(
                f"- {app['name']} | ID: {app['id']}"
            )

        if not applications:
            lines.append("No applications found.")

        return build_response(
            intent,
            "\n\n".join(lines)
        )

    if intent == "pyspark_slow_applications":

        slow_apps = get_slow_applications()

        lines = [
            "**Slow Spark Applications**",
            "Threshold: 15 seconds"
        ]

        for app in slow_apps:

            lines.append(
                f"- {app['name']} | "
                f"{app['duration_seconds']} seconds"
            )

        if not slow_apps:
            lines.append("No matching slow applications.")

        return build_response(
            intent,
            "\n\n".join(lines)
        )

    app = extract_spark_application(
        question,
        applications
    )

    if app is None:

        return build_response(
            intent,
            "Please specify one available Spark "
            "application name or application ID.",
            False
        )

    app_id = app["id"]

    attempt = max(
        app.get("attempts", []),
        key=lambda item: item.get("startTimeEpoch", 0),
        default={}
    )

    attempt_id = attempt.get("attemptId")

    lines = [
        f"**Spark Investigation: {app['name']}**",
        f"Application ID: {app_id}"
    ]

    if intent == "pyspark_jobs":

        jobs = get_jobs(app_id, attempt_id)

        for job in jobs:

            lines.append(
                f"- Job {job['jobId']} | "
                f"Status: {job.get('status')}"
            )

    elif intent == "pyspark_failed_jobs":

        jobs = get_failed_jobs(app_id, attempt_id)

        if not jobs:
            lines.append("No failed Spark jobs found.")

        for job in jobs:

            lines.append(
                f"- Job {job['jobId']} | FAILED | "
                f"Failed tasks: "
                f"{job.get('numFailedTasks', 0)}"
            )

    elif intent == "pyspark_stages":

        for stage in get_stages(app_id, attempt_id):

            lines.append(
                f"- Stage {stage['stageId']} | "
                f"Status: {stage.get('status')} | "
                f"Tasks: {stage.get('numTasks', 0)} | "
                f"Failed tasks: "
                f"{stage.get('numFailedTasks', 0)}"
            )

    elif intent == "pyspark_tasks":

        for stage in get_stages(app_id, attempt_id):

            tasks = get_stage_tasks(
                app_id,
                stage["stageId"],
                stage.get("attemptId", 0),
                attempt_id,
                length=100
            )

            for task in tasks:

                lines.append(
                    f"- Stage {stage['stageId']} | "
                    f"Task {task.get('taskId')} | "
                    f"Status: {task.get('status')} | "
                    f"Duration: {task.get('duration')} ms"
                )

    elif intent == "pyspark_executor_metrics":

        for executor in get_executors(
            app_id, attempt_id
        ):

            lines.append(
                f"- Executor: {executor.get('id')} | "
                f"Active: {executor.get('isActive')} | "
                f"Failed tasks: "
                f"{executor.get('failedTasks', 0)} | "
                f"Storage memory used: "
                f"{format_bytes(executor.get('memoryUsed'))} | "
                f"Storage memory capacity: "
                f"{format_bytes(executor.get('maxMemory'))}"
            )

        lines.append(
            "Storage memory metrics do not represent "
            "total JVM heap usage."
        )

    elif intent == "pyspark_shuffle_metrics":

        for stage in get_shuffle_metrics(
            app_id, attempt_id
        ):

            lines.append(
                f"- Stage {stage['stage_id']} | "
                f"Shuffle read: "
                f"{format_bytes(stage['shuffle_read_bytes'])} | "
                f"Shuffle write: "
                f"{format_bytes(stage['shuffle_write_bytes'])} | "
                f"Disk spill: "
                f"{format_bytes(stage['disk_spill_bytes'])}"
            )

        lines.append(
            "**Recommendation:** Review unnecessary "
            "repartitioning, join strategies, partition "
            "sizes and shuffle spill."
        )

    elif intent == "pyspark_data_skew":

        metrics = get_skew_metrics(
            app_id, attempt_id
        )

        suspected = False

        for stage in metrics:

            lines.append(
                f"- Stage {stage['stage_id']} | "
                f"Duration ratio: "
                f"{stage['duration_ratio']} | "
                f"Shuffle ratio: "
                f"{stage['shuffle_ratio']} | "
                f"Suspected skew: "
                f"{stage['suspected_skew']}"
            )

            if stage["suspected_skew"]:
                suspected = True

        if suspected:

            lines.append(
                "**Recommendation:** Investigate skewed "
                "join keys, AQE skew join optimization, "
                "broadcast joins and key salting."
            )

        else:

            lines.append(
                "No strong evidence of data skew "
                "was found in the analyzed tasks."
            )

    elif intent in (
        "pyspark_root_cause",
        "pyspark_error_analysis"
    ):

        evidence = collect_failure_evidence(
            app_id, attempt_id
        )

        if not evidence:

            lines.append(
                "No failure details were available "
                "in Spark History Server."
            )

            lines.append(
                "Additional driver or executor logs "
                "may be required."
            )

            return build_response(
                intent,
                "\n\n".join(lines),
                False
            )

        combined_error = "\n".join(
            item["error"]
            for item in evidence
        )

        analysis = analyze_error(combined_error)

        lines.extend([
            f"**Likely root cause:** "
            f"{analysis['root_cause']}",

            f"**Evidence:** "
            f"{combined_error[:1500]}",

            f"**Recommended solution:** "
            f"{analysis['solution']}",

            f"**Prevention:** "
            f"{analysis['prevention']}"
        ])

    else:

        return None

    return build_response(
        intent,
        "\n\n".join(lines)
    )