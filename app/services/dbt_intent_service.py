
import re


# ==================================================
# 1. Identify dbt intent
# ==================================================

def identify_dbt_intent(question: str):

    question = question.lower().strip()

    # Model lineage and impact analysis
    if re.search(
        r"\b(lineage|upstream|downstream|dependencies|"
        r"dependency|impact|affected)\b",
        question
    ):
        return "dbt_model_lineage"

    # Failed data quality tests
    if re.search(
        r"\b(failed|failing|failures|errors?)\b",
        question
    ) and re.search(
        r"\b(tests?|quality)\b",
        question
    ):
        return "dbt_failed_tests"

    # Warnings
    if re.search(
        r"\b(warnings?|warn)\b",
        question
    ):
        return "dbt_warnings"

    # Failed models
    if re.search(
        r"\b(failed|failing|failures|errors?)\b",
        question
    ) and re.search(
        r"\bmodels?\b",
        question
    ):
        return "dbt_failed_models"

    # Slow models
    if re.search(
        r"\b(slow|slowest|longest|taking more than|"
        r"longer than)\b",
        question
    ):
        return "dbt_slow_models"

    # Execution logs
    if re.search(r"\blogs?\b", question):
        return "dbt_recent_logs"

    # Individual execution details
    if re.search(
        r"\b(details|status|execution time)\b",
        question
    ):
        return "dbt_execution_details"

    # Latest execution summary
    if re.search(
        r"\b(summary|latest|recent|overview|"
        r"last run|execution)\b",
        question
    ):
        return "dbt_run_summary"

    return None


# ==================================================
# 2. Extract model name
# ==================================================

def extract_dbt_model_name(question: str):

    question = question.lower()

    supported_models = [
        "stg_customers",
        "stg_orders",
        "stg_payments",
        "customer_revenue",
        "payment_analytics"
    ]

    matches = [
        model
        for model in supported_models
        if re.search(
            rf"\b{re.escape(model)}\b",
            question
        )
    ]

    if len(matches) == 1:
        return matches[0]

    return None


# ==================================================
# 3. Extract execution threshold
# ==================================================

def extract_dbt_threshold(question: str):

    question = question.lower()

    match = re.search(
        r"(?:more than|longer than|at least|over|above)"
        r"\s+(-?\d+(?:\.\d+)?)\s*"
        r"(seconds?|secs?|minutes?|mins?|hours?|hrs?)\b",
        question
    )

    if not match:
        return 10.0

    value = float(match.group(1))
    unit = match.group(2)

    if unit.startswith("min"):
        value *= 60

    elif unit.startswith(("hour", "hr")):
        value *= 3600

    return value
