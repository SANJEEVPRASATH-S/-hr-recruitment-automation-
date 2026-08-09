"""
database.py
------------
Handles the SQLite database connection and schema for the HR Recruitment
Automation System. Uses Python's built-in sqlite3 module -- no external
ORM required, which keeps the stack simple and easy to explain.
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "instance", "recruitment.db")


def get_db_connection():
    """Returns a connection to the SQLite database with row access by column name."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Creates the database schema if it doesn't already exist."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = get_db_connection()
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS candidates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            job_role TEXT NOT NULL,
            joining_date TEXT NOT NULL,
            selection_status TEXT NOT NULL DEFAULT 'Pending',
            offer_letter_path TEXT,
            email_status TEXT NOT NULL DEFAULT 'Not Sent',
            email_sent_at TEXT,
            created_at TEXT NOT NULL DEFAULT (datetime('now')),
            updated_at TEXT NOT NULL DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS activity_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            candidate_id INTEGER,
            action TEXT NOT NULL,
            details TEXT,
            created_at TEXT NOT NULL DEFAULT (datetime('now')),
            FOREIGN KEY (candidate_id) REFERENCES candidates (id) ON DELETE CASCADE
        );
        """
    )
    conn.commit()
    conn.close()


def log_activity(candidate_id, action, details=""):
    """Records an entry in the activity log, shown on the dashboard's recent activity feed."""
    conn = get_db_connection()
    conn.execute(
        "INSERT INTO activity_log (candidate_id, action, details) VALUES (?, ?, ?)",
        (candidate_id, action, details),
    )
    conn.commit()
    conn.close()
