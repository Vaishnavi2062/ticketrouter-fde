
import os
import sqlite3
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATABASE_PATH = Path(
    os.getenv(
        "DATABASE_PATH",
        str(PROJECT_ROOT / "data" / "tickets.db")
    )
)


def get_connection():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def init_db():
    connection = get_connection()

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticket_text TEXT NOT NULL,
                predicted_queue TEXT NOT NULL,
                confidence REAL NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.commit()

    finally:
        connection.close()


def create_ticket(ticket_text, predicted_queue, confidence):
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO tickets (
                ticket_text,
                predicted_queue,
                confidence
            )
            VALUES (?, ?, ?)
            """,
            (ticket_text, predicted_queue, confidence)
        )

        connection.commit()

        return cursor.lastrowid

    finally:
        connection.close()


def get_tickets():
    connection = get_connection()

    try:
        cursor = connection.execute(
            "SELECT * FROM tickets ORDER BY id DESC"
        )

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()
