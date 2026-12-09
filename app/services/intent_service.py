import re


def identify_intent(question: str) -> str:

    question = question.lower().strip()

    # Complex investigation
    if re.search(
        r"\b(optimize|optimization|prevent|prevention|"
        r"recommend|investigate|troubleshoot|fix|resolve)\b",
        question
    ):
        return "complex_analysis"

    # Failed pipelines
    if re.search(r"\bfailed pipelines\b", question):
        return "failed_pipelines"

    # Pipeline status
    if re.search(r"\bstatus\b", question):
        return "pipeline_status"

    # Recorded root cause
    if re.search(
        r"\broot cause\b|\bwhy\b.*\b(fail|failed)\b",
        question
    ):
        return "root_cause"

    # Error details
    if re.search(r"\b(error|exception)\b", question):
        return "error_details"

    # Historical incidents
    if re.search(r"\b(history|historical|incidents)\b", question):
        return "incident_history"

    # General questions
    return "general_question"