import sqlite3
import os
from pathlib import Path
from datetime import datetime

DB_FILE = Path(__file__).parent.parent.parent / "data" / "bot_data.db"


def get_db_connection():
    """Establishes a connection to the SQLite database."""
    os.makedirs(DB_FILE.parent, exist_ok=True)
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def mark_as_mastered(user_id: int, intent_id: str):
    """Marks a specific prompt as mastered by the user."""
    conn = get_db_connection()
    cursor = conn.cursor()
    # Use IGNORE to prevent errors if the user masters the same item twice
    cursor.execute("""
        INSERT OR IGNORE INTO user_mastery (user_id, intent_id) VALUES (?, ?)
    """, (user_id, intent_id))
    conn.commit()
    conn.close()

def get_mastered_intents(user_id: int) -> list:
    """Gets a list of all intent_ids a user has mastered."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT intent_id FROM user_mastery WHERE user_id = ?", (user_id,))
    rows = cursor.fetchall()
    conn.close()
    return [row['intent_id'] for row in rows]


def initialize_db():
    """Creates the database tables if they don't already exist."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    cursor.execute('''
           CREATE TABLE IF NOT EXISTS user_mastery (
               user_id INTEGER NOT NULL,
               intent_id TEXT NOT NULL,
               PRIMARY KEY (user_id, intent_id),
               FOREIGN KEY (user_id) REFERENCES users (id)
           )
       ''')
    conn.commit()
    conn.close()

    # Progress table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS progress (
            user_id INTEGER PRIMARY KEY,
            total_points INTEGER DEFAULT 0,
            level INTEGER DEFAULT 1,
            streak INTEGER DEFAULT 0,
            last_correct_timestamp TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')

    # Interactions table for logging
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS interactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            language TEXT NOT NULL,
            prompt TEXT NOT NULL,
            recognized_text TEXT,
            expected_text TEXT,
            is_correct BOOLEAN,
            points_delta INTEGER,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')

    conn.commit()
    conn.close()


def get_or_create_user(username: str) -> dict:
    """Gets a user by username or creates a new one if not found."""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
    user = cursor.fetchone()

    if user is None:
        cursor.execute("INSERT INTO users (username) VALUES (?)", (username,))
        conn.commit()
        user_id = cursor.lastrowid
        cursor.execute("INSERT INTO progress (user_id) VALUES (?)", (user_id,))
        conn.commit()
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        user = cursor.fetchone()

    # Get progress as well
    cursor.execute("SELECT * FROM progress WHERE user_id = ?", (user['id'],))
    progress = cursor.fetchone()

    conn.close()
    return {"user": dict(user), "progress": dict(progress)}


def update_user_progress(user_id: int, points: int, streak: int, level: int, last_correct: datetime = None):
    """Updates the user's progress in the database."""
    conn = get_db_connection()
    cursor = conn.cursor()

    if last_correct:
        cursor.execute("""
            UPDATE progress 
            SET total_points = ?, streak = ?, level = ?, last_correct_timestamp = ?
            WHERE user_id = ?
        """, (points, streak, level, last_correct, user_id))
    else:
        cursor.execute("""
            UPDATE progress 
            SET total_points = ?, streak = ?, level = ?
            WHERE user_id = ?
        """, (points, streak, level, user_id))

    conn.commit()
    conn.close()


def log_interaction(user_id: int, lang: str, prompt: str, recognized: str, expected: str, correct: bool, points: int):
    """Logs a single user-bot interaction."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO interactions (user_id, language, prompt, recognized_text, expected_text, is_correct, points_delta)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (user_id, lang, prompt, recognized, expected, correct, points))
    conn.commit()
    conn.close()


if __name__ == '__main__':
    print("Initializing database...")
    initialize_db()
    print(f"Database created at {DB_FILE}")
    user_data = get_or_create_user("TestUser")
    print("Created/found test user:", user_data)