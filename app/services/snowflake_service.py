
from app.integrations.snowflake_tools import (
    get_query_history,
    get_failed_queries,
    get_slow_queries,
    get_longest_queries,
    analyze_query
)

from app.services.snowflake_intent_service import (
    identify_snowflake_intent,
    extract_query_id,
    extract_threshold
)


def format_duration(milliseconds):

    seconds = (milliseconds or 0) / 1000

    if seconds >= 60:
        return f"{seconds / 60:.2f} minutes"

    return f"{seconds:.3f} seconds"


def format_query_results(title, queries):

    if not queries:
        return (
            f"### {title}\n\n"
            "No matching queries found in the "
            "last 24 hours."
        )

    lines = [
        f"### {title}",
        "",
        f"Records returned: {len(queries)}",
        ""
    ]

    for index, query in enumerate(queries, 1):

        lines.extend([
            f"**Query {index}**",
            "",
            f"- Query ID: `{query['query_id']}`",
            f"- Status: {query.get('execution_status')}",
            f"- Warehouse: "
            f"{query.get('warehouse_name') or 'N/A'}",
            f"- Duration: "
            f"{format_duration(query.get('total_elapsed_time'))}"
        ])

        error = query.get("error_message")

        if error:
            lines.append(f"- Reported error: {error}")

        lines.extend(["", "---", ""])

    lines.append(
        "Source: Snowflake ACCOUNT_USAGE.QUERY_HISTORY. "
        "Data may be delayed."
    )

    return "\n".join(lines)


def format_diagnostics(result):

    if result["status"] == "NOT_FOUND":
        return (
            "Query record not available. Verify the "
            "query ID or allow time for history ingestion."
        )

    lines = [
        "### Snowflake query diagnostics",
        "",
        f"- Query ID: `{result['query_id']}`",
        f"- Status: {result['status']}",
        f"- Warehouse: {result.get('warehouse')}",
        f"- Duration: {result['duration_seconds']} seconds",
        f"- Potential issues: {result['total_findings']}",
        ""
    ]

    for index, finding in enumerate(
        result["findings"], 1
    ):

        lines.extend([
            f"**Finding {index}: {finding['issue']}**",
            "",
            f"- Severity: {finding['severity']}",
            f"- Evidence: {finding['evidence']}",
            f"- Recommendation: "
            f"{finding['recommendation']}",
            ""
        ])

    lines.extend([
        f"**Summary:** {result['summary']}",
        "",
        "Source: Snowflake query history."
    ])

    return "\n".join(lines)


def process_snowflake_question(question: str):

    intent = identify_snowflake_intent(question)

    if intent is None:
        return None

    if intent == "snowflake_failed_queries":

        queries = get_failed_queries(
            hours=24,
            limit=5
        )

        answer = format_query_results(
            "Failed Snowflake queries",
            queries
        )

    elif intent == "snowflake_slow_queries":

        threshold = extract_threshold(question)

        queries = get_slow_queries(
            hours=24,
            threshold_seconds=threshold,
            limit=5
        )

        answer = format_query_results(
            f"Snowflake queries taking at least "
            f"{threshold:g} seconds",
            queries
        )

    elif intent == "snowflake_longest_queries":

        queries = get_longest_queries(
            hours=24,
            limit=5
        )

        answer = format_query_results(
            "Longest completed Snowflake queries",
            queries
        )

    elif intent == "snowflake_query_history":

        queries = get_query_history(
            hours=24,
            limit=5
        )

        answer = format_query_results(
            "Recent Snowflake queries",
            queries
        )

    elif intent == "snowflake_query_analysis":

        query_id = extract_query_id(question)

        if not query_id:

            return {
                "intent": intent,
                "answer": (
                    "Please provide the Snowflake query ID "
                    "that you want me to investigate."
                ),
                "context_available": False
            }

        result = analyze_query(query_id)

        return {
            "intent": intent,
            "answer": format_diagnostics(result),
            "context_available":
                result["status"] != "NOT_FOUND"
        }

    else:
        return None

    return {
        "intent": intent,
        "answer": answer,
        "context_available": bool(queries)
    }
