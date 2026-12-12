
from app.database.queries import get_failed_pipelines


def generate_direct_response(
    intent: str,
    context: dict | None = None
) -> str | None:

    # 1. Show failed pipeline runs
    if intent == "failed_pipelines":

        pipelines = get_failed_pipelines()

        if not pipelines:
            return "No failed pipeline runs found."

        results = ["Failed pipeline runs:"]

        for pipeline in pipelines:
            results.append(
                f"- {pipeline['pipeline_name']}: "
                f"{pipeline['error_message']}"
            )

        return "\n".join(results)

    # 2. Check whether pipeline context exists
    if context is None:
        return None

    details = context["pipeline_details"]
    name = context["pipeline_name"]

    # 3. Pipeline status
    if intent == "pipeline_status":
        return (
            f"Pipeline: {name}\n"
            f"Status: {details['status']}"
        )

    # 4. Recorded root cause
    if intent == "root_cause":
        return (
            f"Pipeline: {name}\n"
            f"Status: {details['status']}\n"
            f"Recorded root cause: "
            f"{details.get('root_cause') or 'Not available'}"
        )

    # 5. Error details
    if intent == "error_details":
        return (
            f"Pipeline: {name}\n"
            f"Error: "
            f"{details.get('error_message') or 'No error recorded'}"
        )

    # 6. Unsupported intent
    return None
