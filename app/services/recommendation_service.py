def generate_recommendation(context: dict | None = None) -> str:

    if context is None:
        return "Pipeline information is not available."

    details = context["pipeline_details"]
    name = context["pipeline_name"]

    if details["status"] == "SUCCESS":
        return f"Pipeline {name} completed successfully."

    root_cause = details.get("root_cause")
    solution = details.get("recommended_solution")
    severity = details.get("severity")

    return (
        f"Pipeline: {name}\n"
        f"Status: {details['status']}\n"
        f"Error: {details.get('error_message') or 'Not available'}\n"
        f"Recorded root cause: {root_cause or 'Not available'}\n"
        f"Recorded solution: {solution or 'Further investigation required'}\n"
        f"Severity: {severity or 'Unknown'}"
    )
