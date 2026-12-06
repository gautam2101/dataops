from app.database.connection import get_db_connection


def insert_sample_data():

    conn = get_db_connection()
    cursor = conn.cursor()

    pipeline_data = [
        (
            "orders_etl",
            "SUCCESS",
            "2026-12-06 10:00:00",
            "2026-12-06 10:05:00",
            None
        ),
        (
            "customer_etl",
            "FAILED",
            "2026-12-06 10:10:00",
            "2026-12-06 10:15:00",
            "OutOfMemoryError: Java heap space"
        ),
        (
            "payment_etl",
            "FAILED",
            "2026-12-06 10:20:00",
            "2026-12-06 10:22:00",
            "ConnectionTimeout: Database connection timed out"
        )
    ]

    cursor.executemany("""
        INSERT INTO pipeline_runs (
            pipeline_name,
            status,
            start_time,
            end_time,
            error_message
        )
        VALUES (?, ?, ?, ?, ?)
    """, pipeline_data)

    conn.commit()
    conn.close()

    print("Sample pipeline records inserted successfully!")


if __name__ == "__main__":
    insert_sample_data()