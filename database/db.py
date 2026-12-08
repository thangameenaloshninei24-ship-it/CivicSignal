
import sqlite3
from pathlib import Path

# Find the project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Database file location
DATABASE_PATH = BASE_DIR / "database" / "civicsignal.db"

# SQL schema location
SCHEMA_PATH = BASE_DIR / "database" / "schema.sql"


def get_connection():
    """Create and return a SQLite database connection."""
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    """Create database tables using the SQL schema."""
    connection = get_connection()

    try:
        with open(SCHEMA_PATH, "r", encoding="utf-8") as schema_file:
            connection.executescript(schema_file.read())

        connection.commit()
        print("CivicSignal database initialized successfully!")

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
