import re
from typing import Optional


PLATFORM_PATTERNS = {
    "snowflake": r"\bsnowflake\b",
    "pyspark": r"\b(pyspark|spark)\b",
    "dbt": r"\bdbt\b",
    "airflow": r"\bairflow\b"
}


def identify_platform(question: str) -> Optional[str]:
    """
    Identify the platform mentioned in a user question.

    Supported platforms:
        - Snowflake
        - PySpark / Spark
        - dbt
        - Airflow

    Returns:
        Platform name if exactly one platform is detected.
        None if no platform or multiple platforms are detected.
    """

    if not question or not isinstance(question, str):
        return None

    question = question.strip().lower()

    platforms = [
        platform
        for platform, pattern in PLATFORM_PATTERNS.items()
        if re.search(pattern, question)
    ]

    if len(platforms) == 1:
        return platforms[0]

    return None