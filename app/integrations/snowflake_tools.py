
from snowflake.connector import DictCursor

from app.integrations.snowflake_connection import (
    get_snowflake_connection
)


BASE_QUERY = """
SELECT
    QUERY_ID,
    QUERY_TEXT,
    QUERY_TYPE,
    EXECUTION_STATUS,
    ERROR_CODE,
    ERROR_MESSAGE,
    USER_NAME,
    WAREHOUSE_NAME,
    WAREHOUSE_SIZE,
    START_TIME,
    END_TIME,
    TOTAL_ELAPSED_TIME,
    EXECUTION_TIME,
    COMPILATION_TIME,
    BYTES_SCANNED,
    PARTITIONS_SCANNED,
    PARTITIONS_TOTAL,
    BYTES_SPILLED_TO_LOCAL_STORAGE,
    BYTES_SPILLED_TO_REMOTE_STORAGE,
    QUEUED_OVERLOAD_TIME,
    QUEUED_PROVISIONING_TIME
FROM SNOWFLAKE.ACCOUNT_USAGE.QUERY_HISTORY
WHERE COALESCE(QUERY_TAG, '') != 'DATAOPS_AI_MONITORING'
"""


def execute_query(sql, params=()):

    with get_snowflake_connection() as conn:

        with conn.cursor(DictCursor) as cursor:

            cursor.execute(sql, params)

            return [
                {
                    key.lower(): value
                    for key, value in row.items()
                }
                for row in cursor.fetchall()
            ]


def validate_inputs(hours, limit):

    if not isinstance(hours, int) or not 1 <= hours <= 168:
        raise ValueError("Hours must be between 1 and 168")

    if not isinstance(limit, int) or not 1 <= limit <= 100:
        raise ValueError("Limit must be between 1 and 100")


def get_query_history(hours=24, limit=20):

    validate_inputs(hours, limit)

    sql = BASE_QUERY + """
        AND START_TIME >= DATEADD(
            'hour', %s, CURRENT_TIMESTAMP()
        )
        ORDER BY START_TIME DESC
        LIMIT %s
    """

    return execute_query(sql, (-hours, limit))


def get_failed_queries(hours=24, limit=20):

    validate_inputs(hours, limit)

    sql = BASE_QUERY + """
        AND START_TIME >= DATEADD(
            'hour', %s, CURRENT_TIMESTAMP()
        )
        AND UPPER(EXECUTION_STATUS)
            IN ('FAIL', 'INCIDENT')
        ORDER BY START_TIME DESC
        LIMIT %s
    """

    return execute_query(sql, (-hours, limit))


def get_slow_queries(
    hours=24,
    threshold_seconds=60,
    limit=20
):

    validate_inputs(hours, limit)

    if threshold_seconds <= 0:
        raise ValueError("Threshold must be positive")

    threshold_ms = threshold_seconds * 1000

    sql = BASE_QUERY + """
        AND START_TIME >= DATEADD(
            'hour', %s, CURRENT_TIMESTAMP()
        )
        AND UPPER(EXECUTION_STATUS) = 'SUCCESS'
        AND TOTAL_ELAPSED_TIME >= %s
        ORDER BY TOTAL_ELAPSED_TIME DESC
        LIMIT %s
    """

    return execute_query(
        sql,
        (-hours, threshold_ms, limit)
    )


def get_longest_queries(hours=24, limit=10):

    validate_inputs(hours, limit)

    sql = BASE_QUERY + """
        AND START_TIME >= DATEADD(
            'hour', %s, CURRENT_TIMESTAMP()
        )
        AND UPPER(EXECUTION_STATUS) = 'SUCCESS'
        ORDER BY TOTAL_ELAPSED_TIME DESC
        LIMIT %s
    """

    return execute_query(sql, (-hours, limit))


def get_query_details(query_id):

    if not query_id or not query_id.strip():
        raise ValueError("Query ID cannot be empty")

    sql = BASE_QUERY + """
        AND QUERY_ID = %s
        LIMIT 1
    """

    results = execute_query(sql, (query_id,))

    return results[0] if results else None


def analyze_query(query_id):

    query = get_query_details(query_id)

    if query is None:
        return {
            "query_id": query_id,
            "status": "NOT_FOUND",
            "message": "Query history record not available"
        }

    findings = []

    elapsed_ms = query.get("total_elapsed_time") or 0

    local_spill = (
        query.get("bytes_spilled_to_local_storage") or 0
    )

    remote_spill = (
        query.get("bytes_spilled_to_remote_storage") or 0
    )

    scanned = query.get("partitions_scanned") or 0
    total = query.get("partitions_total") or 0

    queued_ms = query.get("queued_overload_time") or 0

    status = str(
        query.get("execution_status") or ""
    ).upper()

    # 1. Query failure

    if status in ("FAIL", "INCIDENT"):

        findings.append({
            "issue": "Query execution failure",
            "severity": "HIGH",
            "evidence": query.get("error_message"),
            "recommendation": (
                "Investigate the error code, SQL statement "
                "and affected database objects."
            )
        })

    # 2. Remote storage spilling

    if remote_spill > 0:

        findings.append({
            "issue": "Remote storage spilling",
            "severity": "HIGH",
            "evidence": {
                "remote_spill_bytes": remote_spill
            },
            "recommendation": (
                "Inspect expensive joins and aggregations. "
                "Reduce intermediate data volume and "
                "evaluate a larger warehouse if required."
            )
        })

    # 3. Local storage spilling

    if local_spill > 0:

        findings.append({
            "issue": "Local storage spilling",
            "severity": "MEDIUM",
            "evidence": {
                "local_spill_bytes": local_spill
            },
            "recommendation": (
                "Inspect memory-intensive query operators "
                "and optimize joins and aggregations."
            )
        })

    # 4. Partition scanning

    scan_percentage = None

    if total > 0:

        scan_percentage = round(
            scanned / total * 100, 2
        )

        if scan_percentage >= 80 and total >= 100:

            findings.append({
                "issue": "High partition scan ratio",
                "severity": "MEDIUM",
                "evidence": {
                    "partitions_scanned": scanned,
                    "partitions_total": total,
                    "scan_percentage": scan_percentage
                },
                "recommendation": (
                    "Check whether the query should be "
                    "selective. Review filter predicates "
                    "and clustering effectiveness."
                )
            })

    # 5. Warehouse queuing

    if queued_ms >= 5000:

        findings.append({
            "issue": "Warehouse overload queuing",
            "severity": "MEDIUM",
            "evidence": {
                "queued_seconds": queued_ms / 1000
            },
            "recommendation": (
                "Review concurrent workloads, workload "
                "isolation and warehouse scaling options."
            )
        })

    return {
        "query_id": query_id,
        "status": status,
        "warehouse": query.get("warehouse_name"),
        "duration_seconds": elapsed_ms / 1000,
        "partition_scan_percentage": scan_percentage,
        "total_findings": len(findings),
        "findings": findings,
        "summary": (
            "Potential issues identified. "
            "Validate using Query Profile."
            if findings else
            "No issues detected by current diagnostic rules."
        )
    }
