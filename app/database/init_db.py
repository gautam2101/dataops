from app.database.connection import get_db_connection


def create_tables():

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pipeline_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pipeline_name TEXT NOT NULL,
            status TEXT NOT NULL,
            start_time TEXT,
            end_time TEXT,
            error_message TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS incidents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pipeline_run_id INTEGER,
            root_cause TEXT NOT NULL,
            recommended_solution TEXT,
            severity TEXT,
            FOREIGN KEY (pipeline_run_id)
                REFERENCES pipeline_runs(id)
        )
    """)

    conn.commit()
    conn.close()

    print("both tables created successfully!")


if __name__ == "__main__":
    create_tables()