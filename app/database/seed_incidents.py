from app.database.connection import get_db_connection


def insert_sample_incidents():

    conn = get_db_connection()
    cursor = conn.cursor()

    incident_data = [
        (
            2,
            "Insufficient executor memory caused Spark job failure",
            "Increase executor memory and optimize partition sizes",
            "HIGH"
        ),
        (
            3,
            "Database connection timed out during pipeline execution",
            "Check database availability, connection limits and timeout settings",
            "MEDIUM"
        )
    ]

    cursor.executemany("""
        INSERT INTO incidents (
            pipeline_run_id,
            root_cause,
            recommended_solution,
            severity
        )
        VALUES (?, ?, ?, ?)
    """, incident_data)

    conn.commit()
    conn.close()

    print("Sample incident records inserted successfully!")


if __name__ == "__main__":
    insert_sample_incidents()