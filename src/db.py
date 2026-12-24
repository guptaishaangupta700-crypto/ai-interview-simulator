from datetime import datetime
from pathlib import Path
import sqlite3

# Database file ka path root directory me
DB_PATH = Path("interview.db")


def get_connection(db_path=DB_PATH):
  """SQLite connection banata hai aur foreign keys enable karta hai."""
  conn = sqlite3.connect(db_path)
  conn.row_factory = sqlite3.Row  # Dict-like access ke liye (row['username'])
  conn.execute("PRAGMA foreign_keys = ON;")
  return conn


def init_db(db_path=DB_PATH):
  """Database tables create karta hai agar pehle se nahi bani hain."""
  with get_connection(db_path) as conn:
    cursor = conn.cursor()

    # 1. Users Table
    cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)

    # 2. Sessions Table
    cursor.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                domain TEXT NOT NULL,
                difficulty TEXT NOT NULL,
                total_score REAL DEFAULT 0.0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            );
        """)

    # 3. Answers Table
    cursor.execute("""
            CREATE TABLE IF NOT EXISTS answers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                question_id INTEGER NOT NULL,
                question_text TEXT NOT NULL,
                user_answer TEXT NOT NULL,
                feedback TEXT,
                score REAL DEFAULT 0.0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (session_id) REFERENCES sessions (id) ON DELETE CASCADE
            );
        """)

    conn.commit()
  print("✅ Database tables initialized successfully!")


# --- Helper Functions (Jo hum aage Engine aur UI me use karenge) ---


def get_or_create_user(username: str, db_path=DB_PATH) -> int:
  """Username se user ka id nikalta hai, agar nahi hai to naya user banata hai."""
  username = username.strip()
  if not username:
    raise ValueError("Username khali nahi ho sakta!")

  with get_connection(db_path) as conn:
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
    row = cursor.fetchone()

    if row:
      return row["id"]

    cursor.execute("INSERT INTO users (username) VALUES (?)", (username,))
    conn.commit()
    return cursor.lastrowid


def create_session(
    user_id: int, domain: str, difficulty: str, db_path=DB_PATH
) -> int:
  """Ek naya interview session shuru karta hai aur session_id return karta hai."""
  with get_connection(db_path) as conn:
    cursor = conn.cursor()
    cursor.execute(
        """
            INSERT INTO sessions (user_id, domain, difficulty)
            VALUES (?, ?, ?)
        """,
        (user_id, domain, difficulty),
    )
    conn.commit()
    return cursor.lastrowid


def save_answer(
    session_id: int,
    question_id: int,
    question_text: str,
    user_answer: str,
    feedback: str = "",
    score: float = 0.0,
    db_path=DB_PATH,
) -> int:
  """User ka answer aur uska evaluation score save karta hai."""
  with get_connection(db_path) as conn:
    cursor = conn.cursor()
    cursor.execute(
        """
            INSERT INTO answers (
                session_id, question_id, question_text, user_answer, feedback, score
            ) VALUES (?, ?, ?, ?, ?, ?)
        """,
        (session_id, question_id, question_text, user_answer, feedback, score),
    )
    conn.commit()
    return cursor.lastrowid


def get_session_history(session_id: int, db_path=DB_PATH):
  """Ek session ke saare questions aur answers fetch karta hai."""
  with get_connection(db_path) as conn:
    cursor = conn.cursor()
    cursor.execute(
        """
            SELECT question_text, user_answer, feedback, score, created_at
            FROM answers
            WHERE session_id = ?
            ORDER BY id ASC
        """,
        (session_id,),
    )
    return cursor.fetchall()


# Quick self-test jab file directly run ho
if __name__ == "__main__":
  init_db()

  # Sanity check: Dummy test
  uid = get_or_create_user("ishaan_test")
  sid = create_session(uid, "Python", "beginner")
  ans_id = save_answer(
      session_id=sid,
      question_id=1,
      question_text="What is a list vs tuple?",
      user_answer="Lists are mutable and tuples are immutable.",
      feedback="Accurate key point.",
      score=8.5,
  )

  history = get_session_history(sid)
  print(f"✅ Sanity Check Passed! User ID: {uid}, Session ID: {sid}")
  print(f"✅ Stored Answer Count: {len(history)} (Score: {history[0]['score']})")
