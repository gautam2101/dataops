
import re


QUERY_ID_PATTERN = (
    r"\b[0-9a-f]{8}-"
    r"[0-9a-f]{4}-"
    r"[0-9a-f]{4}-"
    r"[0-9a-f]{4}-"
    r"[0-9a-f]{12}\b"
)


def extract_query_id(question: str):

    match = re.search(
        QUERY_ID_PATTERN,
        question,
        re.IGNORECASE
    )

    return match.group(0).lower() if match else None


def identify_snowflake_intent(question: str):

    question = question.lower().strip()

    # 1. Analyze a specific query ID
    if extract_query_id(question):
        return "snowflake_query_analysis"

    # 2. Query investigation
    if re.search(
        r"\b(why|analyze|analyse|diagnose|investigate)\b",
        question
    ) and re.search(r"\bquer(?:y|ies)\b", question):

        return "snowflake_query_analysis"

    # 3. Failed queries
    if re.search(
        r"\b(failed|failures|unsuccessful)\b",
        question
    ):
        return "snowflake_failed_queries"

    # 4. Longest-running queries
    if re.search(
        r"\b(longest|slowest)\b",
        question
    ):
        return "snowflake_longest_queries"

    # 5. Slow queries
    if re.search(
        r"\b(slow|slower|taking more than|longer than)\b",
        question
    ):
        return "snowflake_slow_queries"

   
       # 6. Query history
    if re.search(
        r"\b(recent|history|latest|executed|last)\b",
        question
    ) and re.search(
        r"\bquer(?:y|ies)\b",
        question
    ):
        return "snowflake_query_history"

    return None

def extract_threshold(question: str):

    match = re.search(
        r"(?:more than|longer than|at least|over|above)\s+"
        r"(-?\d+(?:\.\d+)?)\s*"
        r"(seconds?|secs?|minutes?|mins?|hours?|hrs?)\b",
        question.lower()
    )

    # Default threshold: 60 seconds
    if not match:
        return 60

    value = float(match.group(1))
    unit = match.group(2)

    # Convert minutes into seconds
    if unit.startswith("min"):
        value *= 60

    # Convert hours into seconds
    elif unit.startswith(("hour", "hr")):
        value *= 3600

    return value
