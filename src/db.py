"""
Database layer for AI Technical Interview Simulator
SQLite schema and CRUD helpers for users, sessions, and answers.
"""

import sqlite3
from contextlib import contextmanager

DB_PATH = "interview.db"


@contextmanager
def get_connection(db_path: str = DB_PATH):
    """Context manager for safe SQLite database connection handling."""
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        yield conn
    finally:
        conn.close()


def init_db(db_path: str = DB_PATH) -> None:
    """Creates tables if they do not exist."""
    create_users_table = """
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """

    create_sessions_table = """
    CREATE TABLE IF NOT EXISTS sessions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        domain TEXT NOT NULL,
        difficulty TEXT NOT NULL,
        status TEXT DEFAULT 'in_progress',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    );
    """

    create_answers_table = """
    CREATE TABLE IF NOT EXISTS answers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id INTEGER NOT NULL,
        question_id INTEGER NOT NULL,
        question_text TEXT NOT NULL,
        user_answer TEXT,
        feedback TEXT,
        score REAL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (session_id) REFERENCES sessions(id) ON DELETE CASCADE
    );
    """

    with get_connection(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute(create_users_table)
        cursor.execute(create_sessions_table)
        cursor.execute(create_answers_table)
        conn.commit()


def get_or_create_user(username: str, db_path: str = DB_PATH) -> int:
    """Returns user_id for existing user or creates a new one."""
    clean_username = username.strip()
    with get_connection(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM users WHERE username = ?", (clean_username,))
        row = cursor.fetchone()
        if row:
            return row[0]

        cursor.execute("INSERT INTO users (username) VALUES (?)", (clean_username,))
        conn.commit()
        return cursor.lastrowid


def create_session(user_id: int, domain: str, difficulty: str, db_path: str = DB_PATH) -> int:
    """Creates a new interview session record and returns its session_id."""
    with get_connection(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO sessions (user_id, domain, difficulty, status)
            VALUES (?, ?, ?, 'in_progress')
            """,
            (user_id, domain, difficulty)
        )
        conn.commit()
        return cursor.lastrowid


def save_answer(
    session_id: int,
    question_id: int,
    question_text: str,
    user_answer: str,
    feedback: str,
    score: float,
    db_path: str = DB_PATH
) -> int:
    """Saves candidate's answer and evaluation metrics into the database."""
    with get_connection(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO answers (session_id, question_id, question_text, user_answer, feedback, score)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (session_id, question_id, question_text, user_answer, feedback, score)
        )
        conn.commit()
        return cursor.lastrowid


def get_session_history(session_id: int, db_path: str = DB_PATH) -> list[dict]:
    """Retrieves all answers and evaluations for a given interview session."""
    with get_connection(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT question_id, question_text, user_answer, feedback, score, created_at
            FROM answers
            WHERE session_id = ?
            ORDER BY id ASC
            """,
            (session_id,)
        )
        rows = cursor.fetchall()
        return [
            {
                "question_id": r[0],
                "question_text": r[1],
                "user_answer": r[2],
                "feedback": r[3],
                "score": r[4],
                "created_at": r[5],
            }
            for r in rows
        ]


def complete_session(session_id: int, db_path: str = DB_PATH) -> bool:
    """Marks an interview session status as 'completed'."""
    try:
        with get_connection(db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE sessions SET status = ? WHERE id = ?",
                ("completed", session_id)
            )
            conn.commit()
            return cursor.rowcount > 0
    except sqlite3.Error as e:
        print(f"❌ Error completing session {session_id}: {e}")
        return False



