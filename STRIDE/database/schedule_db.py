import sqlite3
import pandas as pd
from pathlib import Path
from datetime import datetime

DB_NAME = "data/study_tracker.db"

# --------------------------------------------------
# Connection
# --------------------------------------------------

def connect():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


# --------------------------------------------------
# Create Tables
# --------------------------------------------------

def init_schedule_db():

    conn = connect()
    cur = conn.cursor()

    # ----------------------------------------
    # Subjects
    # ----------------------------------------

    cur.execute("""
    CREATE TABLE IF NOT EXISTS subjects (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        username TEXT NOT NULL,

        subject TEXT NOT NULL,

        original_hours REAL,

        effective_hours REAL

    )
    """)



    # ----------------------------------------
    # Study Schedule
    # ----------------------------------------

    cur.execute("""
    CREATE TABLE IF NOT EXISTS study_schedule(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        username TEXT NOT NULL,

        day TEXT,

        session1 TEXT,

        session2 TEXT,

        session3 TEXT,

        session4 TEXT,

        session5 TEXT

    )
    """)


    # ----------------------------------------
    # Heatmap Progress
    # ----------------------------------------

    cur.execute("""
    CREATE TABLE IF NOT EXISTS study_progress(

       id INTEGER PRIMARY KEY AUTOINCREMENT,

        username TEXT,

        day INTEGER,

        session INTEGER,

        completed INTEGER DEFAULT 0,

        updated_at TEXT

        )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS study_activity(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        username TEXT,

        activity_date TEXT,

        completed_sessions INTEGER DEFAULT 0

    )
""")

    conn.commit()
    conn.close()

# --------------------------------------------------
# Initialize New User
# --------------------------------------------------

def initialize_user(username):

    conn = connect()
    cur = conn.cursor()

    # Already initialized?

    cur.execute(
        "SELECT COUNT(*) FROM subjects WHERE username=?",
        (username,)
    )

    if cur.fetchone()[0] > 0:
        conn.close()
        return

    # ----------------------------------------
    # Import Subjects CSV
    # ----------------------------------------

    subject_csv = pd.read_csv(
        "data/Subject_Study_Time_Table.csv"
    )

    subject_csv.columns = subject_csv.columns.str.strip()

    for _, row in subject_csv.iterrows():

        cur.execute("""

        INSERT INTO subjects(

            username,

            subject,

            original_hours,

            effective_hours

        )

        VALUES(?,?,?,?)

        """,

        (

            username,

            row["Subject"],

            row["Original Video Hours"],

            row["Effective Study Hours (2x + Notes)"]

        ))

    # ----------------------------------------
    # Import Schedule CSV
    # ----------------------------------------

    schedule = pd.read_csv(
        "data/Study_Plan_Schedule.csv"
    )

    for _, row in schedule.iterrows():

        values = row.fillna("").tolist()

        cur.execute("""

        INSERT INTO study_schedule(

            username,

            day,

            session1,

            session2,

            session3,

            session4,

            session5

        )

        VALUES(?,?,?,?,?,?,?)

        """,

        (

            username,

            values[0],

            values[1],

            values[2],

            values[3],

            values[4],

            values[5]

        ))

    conn.commit()
    conn.close()


# --------------------------------------------------
# Subjects
# --------------------------------------------------

def get_subjects(username):

    conn = connect()

    df = pd.read_sql(
        """
        SELECT
            subject AS Subject,
            original_hours AS "Original Video Hours",
            effective_hours AS "Effective Study Hours (2x + Notes)"
        FROM subjects
        WHERE username=?
        """,
        conn,
        params=(username,)
    )

    conn.close()

    return df


def add_subject(

    username,

    subject,

    original,

    effective

):

    conn = connect()

    conn.execute("""

    INSERT INTO subjects(

    username,

    subject,

    original_hours,

    effective_hours

    )

    VALUES(?,?,?,?)

    """,

    (

        username,

        subject,

        original,

        effective

    ))

    conn.commit()

    conn.close()


def delete_subject(

    username,

    subject

):

    conn = connect()

    cur = conn.cursor()

    # Remove subject

    cur.execute(

        """

        DELETE FROM subjects

        WHERE username=?

        AND subject=?

        """,

        (

            username,

            subject

        )

    )

    # Remove subject from schedule

    sessions = [

        "session1",

        "session2",

        "session3",

        "session4",

        "session5"

    ]

    for col in sessions:

        cur.execute(

            f"""

            UPDATE study_schedule

            SET {col}=''

            WHERE username=?

            AND {col}=?

            """,

            (

                username,

                subject

            )

        )

    conn.commit()

    conn.close()


# --------------------------------------------------
# Schedule
# --------------------------------------------------

def get_schedule(username):

    conn = connect()

    df = pd.read_sql(

        """

        SELECT

        day AS Day,

        session1,

        session2,

        session3,

        session4,

        session5

        FROM study_schedule

        WHERE username=?

        """,

        conn,

        params=(username,)

    )

    conn.close()

    return df


def update_schedule(username, day, session, subject):

    session_map = {
        "Session 1": "session1",
        "Session 2": "session2",
        "Session 3": "session3",
        "Session 4": "session4",
        "Session 5": "session5",
    }

    column = session_map.get(session, session)

    conn = connect()

    conn.execute(
        f"""
        UPDATE study_schedule
        SET {column}=?
        WHERE username=?
        AND day=?
        """,
        (
            subject,
            username,
            day
        )
    )

    conn.commit()
    conn.close()


# --------------------------------------------------
# Progress
# --------------------------------------------------

def get_progress(username):

    conn = connect()

    rows = conn.execute(

        """

        SELECT

        day,

        session,

        completed

        FROM study_progress

        WHERE username=?

        """,

        (

            username,

        )

    ).fetchall()

    conn.close()

    progress = {}

    for row in rows:

        progress[f"{row['day']}-{row['session']}"] = bool(row["completed"])

    return progress



def get_activity(username):

    conn = connect()

    df = pd.read_sql(
        """
        SELECT
            activity_date,
            completed_sessions
        FROM study_activity
        WHERE username=?
        ORDER BY activity_date
        """,
        conn,
        params=(username,)
    )

    conn.close()

    return df


def save_progress(

    username,

    day,

    session,

    completed

):

    conn = connect()

    cur = conn.cursor()

    cur.execute(

        """

        SELECT id

        FROM study_progress

        WHERE username=?

        AND day=?

        AND session=?

        """,

        (

            username,

            day,

            session

        )

    )

    row = cur.fetchone()

    if row:

        cur.execute(

            """

            UPDATE study_progress

            SET completed=?,

            updated_at=?

            WHERE id=?

            """,

            (

                int(completed),
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                row["id"]

            )

        )

    else:

        cur.execute(

            """

            INSERT INTO study_progress(

            username,

            day,

            session,

            completed,

            updated_at

            )

            VALUES(?,?,?,?,?)

            """,

            (

                username,
                day,
                session,
                int(completed),
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            )

        )

    conn.commit()

    conn.close()




def update_activity(username):

    conn = connect()
    cur = conn.cursor()

    today = datetime.now().strftime("%Y-%m-%d")

    # Count completed sessions today
    completed_today = cur.execute(
        """
        SELECT COUNT(*)
        FROM study_progress
        WHERE username=?
        AND completed=1
        AND DATE(updated_at)=?
        """,
        (
            username,
            today
        )
    ).fetchone()[0]

    # Existing activity
    row = cur.execute(
        """
        SELECT id, completed_sessions
        FROM study_activity
        WHERE username=?
        AND activity_date=?
        """,
        (
            username,
            today
        )
    ).fetchone()

    if row:

        # ONLY increase activity
        if completed_today > row["completed_sessions"]:

            cur.execute(
                """
                UPDATE study_activity
                SET completed_sessions=?
                WHERE id=?
                """,
                (
                    completed_today,
                    row["id"]
                )
            )

    else:

        cur.execute(
            """
            INSERT INTO study_activity(

                username,
                activity_date,
                completed_sessions

            )

            VALUES(?,?,?)
            """,
            (
                username,
                today,
                completed_today
            )
        )

    conn.commit()
    conn.close()