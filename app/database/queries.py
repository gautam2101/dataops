from app.database.connection import get_db_connection


def get_pipeline_by_name(pipeline_name: str):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            p.id,
            p.pipeline_name,
            p.status,
            p.start_time,
            p.end_time,
            p.error_message,
            i.root_cause,
            i.recommended_solution,
            i.severity

        FROM pipeline_runs p

        LEFT JOIN incidents i
            ON p.id = i.pipeline_run_id

        WHERE p.pipeline_name = ?

        ORDER BY p.id DESC
        LIMIT 1
    """, (pipeline_name,))

    result = cursor.fetchone()

    conn.close()

    if result:
        return dict(result)

    return None


def get_failed_pipelines():

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            id,
            pipeline_name,
            status,
            error_message,
            start_time,
            end_time
        FROM pipeline_runs
        WHERE status = 'FAILED'
        ORDER BY id DESC
    """)

    results = cursor.fetchall()

    conn.close()

    return [dict(row) for row in results]


def get_incidents_by_pipeline(pipeline_name: str):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            p.pipeline_name,
            p.error_message,
            i.root_cause,
            i.recommended_solution,
            i.severity

        FROM pipeline_runs p

        JOIN incidents i
            ON p.id = i.pipeline_run_id

        WHERE p.pipeline_name = ?

        ORDER BY p.id DESC
    """, (pipeline_name,))

    results = cursor.fetchall()

    conn.close()

    return [dict(row) for row in results]


def get_all_pipeline_names():

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT DISTINCT pipeline_name
        FROM pipeline_runs
        ORDER BY pipeline_name
    """)

    results = cursor.fetchall()

    conn.close()

    return [row["pipeline_name"] for row in results]