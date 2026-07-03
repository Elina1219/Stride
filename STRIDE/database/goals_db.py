import sqlite3
from pathlib import Path

DB_PATH = Path("database") / "goals.db"


def _connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_goals_db():
    with _connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS goals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                name TEXT NOT NULL,
                deadline TEXT,
                priority TEXT NOT NULL DEFAULT 'Medium',
                progress INTEGER NOT NULL DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.commit()


def get_goals(username):
    """Return all goals for a user, most recently created first."""
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM goals WHERE username = ? ORDER BY id DESC",
            (username,),
        ).fetchall()
    return [dict(row) for row in rows]


def add_goal(username, name, deadline, priority):
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO goals (username, name, deadline, priority, progress)
            VALUES (?, ?, ?, ?, 0)
            """,
            (username, name, str(deadline), priority),
        )
        conn.commit()


def update_goal(goal_id, name, deadline, priority):
    """Used by the Edit form to update a goal's core fields."""
    with _connect() as conn:
        conn.execute(
            """
            UPDATE goals
            SET name = ?, deadline = ?, priority = ?
            WHERE id = ?
            """,
            (name, str(deadline), priority, goal_id),
        )
        conn.commit()


def update_goal_progress(goal_id, progress):
    with _connect() as conn:
        conn.execute(
            "UPDATE goals SET progress = ? WHERE id = ?",
            (progress, goal_id),
        )
        conn.commit()


def delete_goal(goal_id):
    with _connect() as conn:
        conn.execute("DELETE FROM goals WHERE id = ?", (goal_id,))
        conn.commit()
