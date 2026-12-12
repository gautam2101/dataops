import time

from app.integrations.snowflake_connection import (
    get_snowflake_connection
)

start_time = time.perf_counter()

try:

    with get_snowflake_connection() as conn:

        print("Snowflake connected successfully.")

        with conn.cursor() as cursor:

            cursor.execute("""
                SELECT
                    CURRENT_USER(),
                    CURRENT_ROLE(),
                    CURRENT_WAREHOUSE(),
                    CURRENT_DATABASE(),
                    CURRENT_SCHEMA()
            """)

            result = cursor.fetchone()

            print("User:", result[0])
            print("Role:", result[1])
            print("Warehouse:", result[2])
            print("Database:", result[3])
            print("Schema:", result[4])

    print(
        "Total execution time:",
        round(time.perf_counter() - start_time, 4),
        "seconds"
    )

except Exception as error:

    print("Snowflake connection failed.")
    print(type(error).__name__, str(error))
    raise
