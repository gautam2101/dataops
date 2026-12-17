
import logging
import json

from app.integrations.dbt_tools import (
    get_dbt_run_summary,
    get_dbt_execution_details,
    get_failed_dbt_models,
    get_failed_dbt_tests,
    get_dbt_warnings,
    get_slow_dbt_models,
    get_dbt_model_lineage,
    get_recent_dbt_logs
)

from app.services.dbt_intent_service import (
    identify_dbt_intent,
    extract_dbt_model_name,
    extract_dbt_threshold
)

logger = logging.getLogger(__name__)


# ==================================================
# 1. Format execution summary
# ==================================================

def format_run_summary(summary):

    lines = [
        "### Latest dbt execution summary",
        "",
        f"- Generated at: {summary['generated_at']}",
        f"- Invocation ID: {summary['invocation_id']}",
        f"- dbt version: {summary['dbt_version']}",
        f"- Command: {summary['command']}",
        f"- Total execution time: "
        f"{summary['elapsed_seconds']} seconds",
        f"- Total nodes: {summary['total_nodes']}",
        "",
        "**Execution status:**",
        ""
    ]

    for status, count in summary["status_counts"].items():
        lines.append(f"- {status.upper()}: {count}")

    lines.append("")
    lines.append("Source: dbt run_results.json")

    return "\n".join(lines)


# ==================================================
# 2. Generate diagnostic recommendations
# ==================================================

def get_dbt_recommendation(result):

    message = (result.get("message") or "").lower()
    status = result.get("status")

    if "insufficient privileges" in message or \
       "not authorized" in message:

        return (
            "Check the dbt service role and required "
            "database, schema and table permissions."
        )

    if "does not exist" in message:

        return (
            "Verify the referenced source table, "
            "schema, upstream model and access permissions."
        )

    if "sql compilation error" in message or \
       "syntax error" in message:

        return (
            "Inspect the model SQL and compiled SQL "
            "under target/compiled."
        )

    if "invalid identifier" in message:

        return (
            "Check source column names, aliases "
            "and recent schema changes."
        )

    if "timeout" in message:

        return (
            "Inspect Snowflake query history, warehouse "
            "queue time and query execution performance."
        )

    if result["resource_type"] == "test":

        return (
            "Inspect the failed test definition and "
            "query the violating records."
        )

    if status == "warn":

        return (
            "Review the warning and assess its "
            "downstream business impact."
        )

    if status in ("error", "fail"):

        return (
            "Inspect the execution error, compiled SQL "
            "and upstream dependencies."
        )

    return None


# ==================================================
# 3. Format execution results
# ==================================================

def format_execution_results(title, results):

    lines = [
        f"### {title}",
        "",
        f"Records returned: {len(results)}",
        ""
    ]

    if not results:
        lines.append(
            "No matching records found in the latest execution."
        )

    for index, result in enumerate(results, 1):

        duration = result.get("execution_seconds") or 0

        lines.extend([
            f"**{index}. {result['name']}**",
            "",
            f"- Resource type: {result['resource_type']}",
            f"- Status: {result['status']}",
            f"- Execution time: {duration:.3f} seconds"
        ])

        if result.get("failures") is not None:

            lines.append(
                f"- Failed records: {result['failures']}"
            )

        if result.get("message"):

            lines.append(
                f"- Execution message: {result['message']}"
            )

        recommendation = get_dbt_recommendation(result)

        if recommendation:

            lines.append(
                f"- Suggested investigation: {recommendation}"
            )

        lines.extend(["", "---", ""])

    lines.append("Source: dbt run_results.json")

    return "\n".join(lines)


# ==================================================
# 4. Format model lineage
# ==================================================

def format_model_lineage(result):

    if result["status"] == "NOT_FOUND":

        return (
            f"Model '{result['model_name']}' was not "
            "found in the dbt manifest."
        )

    if result["status"] == "AMBIGUOUS":

        return (
            "Multiple matching models were found: "
            + ", ".join(result["matches"])
        )

    lines = [
        "### dbt model lineage",
        "",
        f"- Model: {result['model_name']}",
        f"- Database: {result['database']}",
        f"- Schema: {result['schema']}",
        f"- Materialization: {result['materialization']}",
        f"- File location: {result['file_path']}",
        "",
        "**Upstream dependencies:**",
        ""
    ]

    if not result["upstream"]:
        lines.append("No upstream dependencies found.")

    for node in result["upstream"]:

        lines.append(
            f"- {node['name']} ({node['resource_type']})"
        )

    lines.extend([
        "",
        "**Downstream dependencies:**",
        ""
    ])

    if not result["downstream"]:
        lines.append("No downstream dependencies found.")

    for node in result["downstream"]:

        lines.append(
            f"- {node['name']} ({node['resource_type']})"
        )

    lines.extend([
        "",
        "**Impact analysis:**",
        "Changes or failures in this model may affect "
        "the listed downstream dependencies.",
        "",
        "Source: dbt manifest.json"
    ])

    return "\n".join(lines)


# ==================================================
# 5. Process dbt questions
# ==================================================

def process_dbt_question(question: str):

    intent = identify_dbt_intent(question)

    if intent is None:
        return None

    try:

        context_available = True

        if intent == "dbt_run_summary":

            result = get_dbt_run_summary()

            answer = format_run_summary(result)

        elif intent == "dbt_execution_details":

            results = get_dbt_execution_details()

            answer = format_execution_results(
                "dbt execution details",
                results
            )

        elif intent == "dbt_failed_models":

            results = get_failed_dbt_models()

            answer = format_execution_results(
                "Failed dbt models",
                results
            )

        elif intent == "dbt_failed_tests":

            results = get_failed_dbt_tests()

            answer = format_execution_results(
                "Failed dbt data quality tests",
                results
            )

        elif intent == "dbt_warnings":

            results = get_dbt_warnings()

            answer = format_execution_results(
                "dbt warnings",
                results
            )

        elif intent == "dbt_slow_models":

            threshold = extract_dbt_threshold(question)

            if threshold <= 0:

                return {
                    "intent": intent,
                    "answer": "Threshold must be positive.",
                    "context_available": False
                }

            results = get_slow_dbt_models(
                threshold_seconds=threshold
            )

            answer = format_execution_results(
                f"dbt models taking at least "
                f"{threshold:g} seconds",
                results
            )

        elif intent == "dbt_model_lineage":

            model_name = extract_dbt_model_name(question)

            if not model_name:

                return {
                    "intent": intent,
                    "answer": (
                        "Please provide one supported dbt "
                        "model name, such as stg_orders."
                    ),
                    "context_available": False
                }

            result = get_dbt_model_lineage(model_name)

            answer = format_model_lineage(result)

            context_available = (
                result["status"] == "FOUND"
            )

        elif intent == "dbt_recent_logs":

            # Raw logs may contain sensitive SQL or data.
            # Do not expose them until redaction is implemented.

            return {
                "intent": intent,
                "answer": (
                    "Raw dbt log access is currently restricted. "
                    "Use execution summaries or failed model "
                    "details for troubleshooting."
                ),
                "context_available": False
            }

        else:
            return None

        return {
            "intent": intent,
            "answer": answer,
            "context_available": context_available
        }

    except FileNotFoundError:

        return {
            "intent": intent,
            "answer": (
                "The required dbt execution artifact is "
                "not available. Execute the appropriate "
                "dbt command to generate it."
            ),
            "context_available": False
        }

    except (json.JSONDecodeError, OSError):

        logger.exception("Unable to read dbt artifacts")

        return {
            "intent": intent,
            "answer": (
                "Unable to read the dbt execution artifacts. "
                "Check artifact integrity and file permissions."
            ),
            "context_available": False
        }
