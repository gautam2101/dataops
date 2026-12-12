
import re


PLATFORM_PATTERNS = {
    "snowflake": r"\bsnowflake\b",
    "pyspark": r"\b(pyspark|spark)\b",
    "dbt": r"\bdbt\b",
    "airflow": r"\bairflow\b"
}


def identify_platform(question: str):

    question = question.lower()

    platforms = [
        platform
        for platform, pattern in PLATFORM_PATTERNS.items()
        if re.search(pattern, question)
    ]

    if len(platforms) == 1:
        return platforms[0]

    return None
