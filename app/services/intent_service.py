
import re


def identify_intent(question: str) -> str:

    question = question.lower().strip()

    # 1. Retrieve a previously recorded solution
    if re.search(
        r"\b(recorded solution|previous solution|"
        r"recorded fix|previous fix|known solution)\b",
        question
    ):
        return "recorded_solution"

    # 2. Complex investigation
    if re.search(
        r"\b(optimize|optimization|prevent|prevention|"
        r"recommend|investigate|troubleshoot|fix|resolve|"
        r"solution)\b",
        question
    ):
        return "complex_analysis"

    # 3. Failed pipelines
    if re.search(r"\bfailed pipelines\b", question):
        return "failed_pipelines"

    # 4. Pipeline status
    if re.search(r"\bstatus\b", question):
        return "pipeline_status"

    # 5. Recorded root cause
    if re.search(
        r"\broot cause\b|\bwhy\b.*\b(fail|failed)\b",
        question
    ):
        return "root_cause"

    # 6. Error details
    if re.search(r"\b(error|exception)\b", question):
        return "error_details"

    # 7. Historical incidents
    if re.search(
        r"\b(history|historical|incidents)\b",
        question
    ):
        return "incident_history"

    # 8. General questions
    return "general_question"
