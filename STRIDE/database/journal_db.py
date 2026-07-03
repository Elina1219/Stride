import sqlite3
import pandas as pd
from datetime import datetime

DB_NAME = "data/study_tracker.db"


def connect():
    return sqlite3.connect(DB_NAME)


def init_journal_db():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS journals(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            year INTEGER,
            link TEXT,
            created_at TEXT
        )
    """)

    conn.commit()
    conn.close()


def add_journal(username, title, description, year, link):

    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO journals
        (username, title, description, year, link, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """,
    (
        username,
        title,
        description,
        year,
        link,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    conn.commit()
    conn.close()


def get_journals(username):

    conn = connect()

    df = pd.read_sql_query(
        """
        SELECT *
        FROM journals
        WHERE username=?
        ORDER BY year DESC, id DESC
        """,
        conn,
        params=(username,)
    )

    conn.close()

    return df


def delete_journal(journal_id):

    conn = connect()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM journals WHERE id=?",
        (journal_id,)
    )

    conn.commit()
    conn.close()