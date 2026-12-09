import sqlite3
from pathlib import Path
from datetime import datetime, timezone

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "memory" / "customer_memory.db"


def _get_connection():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_memory_database():
    """Create the customer interaction table and index if they do not exist."""
    with _get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS customer_interactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id TEXT NOT NULL,
                user_message TEXT NOT NULL,
                assistant_response TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_customer_interactions_customer_time "
            "ON customer_interactions (customer_id, id DESC)"
        )
        connection.commit()


def save_customer_interaction(customer_id, user_message, assistant_response):
    """Save one completed customer/assistant exchange."""
    initialize_memory_database()
    timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with _get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO customer_interactions
                (customer_id, user_message, assistant_response, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (str(customer_id), str(user_message), str(assistant_response), timestamp),
        )
        connection.commit()
        return cursor.lastrowid


def get_recent_memories(customer_id, limit=5):
    """Return recent exchanges for a single customer profile."""
    initialize_memory_database()
    safe_limit = max(1, min(int(limit), 20))
    with _get_connection() as connection:
        rows = connection.execute(
            """
            SELECT user_message, assistant_response, created_at
            FROM customer_interactions
            WHERE customer_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (str(customer_id), safe_limit),
        ).fetchall()
    return [dict(row) for row in reversed(rows)]


def get_memory_count(customer_id="demo_customer"):
    """Return the number of saved interactions for a customer profile."""
    initialize_memory_database()
    with _get_connection() as connection:
        row = connection.execute(
            "SELECT COUNT(*) AS total FROM customer_interactions WHERE customer_id = ?",
            (str(customer_id),),
        ).fetchone()
    return int(row["total"])


# Initialize the database when this module is imported.
initialize_memory_database()
