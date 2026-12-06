
import sqlite3
from pathlib import Path


# Project root directory
BASE_DIR = Path(__file__).resolve().parents[2]

# SQLite database location
DB_PATH = BASE_DIR / "data" / "dataops.db"


def get_db_connection():
    """
    Create and return a SQLite database connection.
    """
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)

    # Return query results as dictionary-like rows
    connection.row_factory = sqlite3.Row

    return connection




if __name__ == "__main__":
    conn = get_db_connection()
    print("SQLite database connected successfully!")
    print(f"Database location: {DB_PATH}")
    conn.close()