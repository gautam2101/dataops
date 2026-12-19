import re


def identify_pyspark_intent(question: str):

    question = question.lower()

    # Reject operational write requests
    if re.search(
        r"\b(kill|restart|cancel|delete|drop|terminate|submit)\b",
        question
    ):
        return "pyspark_unsupported_operation"

    if re.search(
        r"\b(health|healthy|heartbeat)\b",
        question
    ):
        return "pyspark_health"

    if re.search(
        r"\b(why|root cause|rca|diagnose|troubleshoot)\b",
        question
    ):
        return "pyspark_root_cause"

    if re.search(r"\bskew(?:ed)?\b", question):
        return "pyspark_data_skew"

    if re.search(r"\b(shuffle|spill)\b", question):
        return "pyspark_shuffle_metrics"

    if re.search(
        r"\b(memory|oom|out of memory|executor|executors)\b",
        question
    ):
        return "pyspark_executor_metrics"

    if re.search(
        r"\b(slow|longest|latency|duration)\b",
        question
    ):
        return "pyspark_slow_applications"

    if re.search(
        r"\b(log|logs|error|errors)\b",
        question
    ):
        return "pyspark_error_analysis"

    if re.search(
        r"\b(failed|failure|failures)\b",
        question
    ):
        return "pyspark_failed_jobs"

    if re.search(r"\bstages?\b", question):
        return "pyspark_stages"

    if re.search(r"\btasks?\b", question):
        return "pyspark_tasks"

    if re.search(r"\bjobs?\b", question):
        return "pyspark_jobs"

    if re.search(
        r"\b(app|apps|application|applications|pipelines?)\b",
        question
    ):
        return "pyspark_applications"

    return None


def extract_spark_application(question, applications):

    matches = []

    for app in applications:

        identifiers = [
            app.get("name", ""),
            app.get("id", "")
        ]

        for identifier in identifiers:

            if not identifier:
                continue

            pattern = (
                r"(?<![\w.-])"
                + re.escape(identifier)
                + r"(?![\w.-])"
            )

            if re.search(
                pattern,
                question,
                re.IGNORECASE
            ):
                matches.append(app)
                break

    if not matches:
        return None

    names = {
        app.get("name")
        for app in matches
    }

    if len(names) > 1:
        return None

    # Select the most recent matching application
    return max(
        matches,
        key=lambda app: max(
            (
                attempt.get("startTimeEpoch", 0)
                for attempt in app.get("attempts", [])
            ),
            default=0
        )
    )