import sqlite3
import bcrypt

DB_NAME = "data/users.db"


# ==================================================
# Database Initialization
# ==================================================

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS users(
            username TEXT PRIMARY KEY,
            name TEXT,
            email TEXT,
            password TEXT,
            remember_token TEXT
        )
    """)

    # Automatically upgrade older databases
    c.execute("PRAGMA table_info(users)")
    columns = [row[1] for row in c.fetchall()]

    if "remember_token" not in columns:
        c.execute("""
            ALTER TABLE users
            ADD COLUMN remember_token TEXT
        """)

    conn.commit()
    conn.close()


# ==================================================
# Get All Users
# ==================================================

def get_all_users():

    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute("""
        SELECT username,name,email,password
        FROM users
    """)

    rows = c.fetchall()

    conn.close()

    return {
        "usernames": {
            username: {
                "name": name,
                "email": email,
                "password": password,
                "logged_in": False,
                "failed_login_attempts": 0,
            }
            for username, name, email, password in rows
        }
    }


# ==================================================
# Check Existing User
# ==================================================

def user_exists(username):

    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute(
        "SELECT 1 FROM users WHERE username=?",
        (username,),
    )

    exists = c.fetchone() is not None

    conn.close()

    return exists


# ==================================================
# Register User
# ==================================================

def register_user(username, name, email, password):

    hashed_password = bcrypt.hashpw(
    password.encode("utf-8"),
    bcrypt.gensalt()
    ).decode("utf-8")

    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute(
        """
        INSERT INTO users(
            username,
            name,
            email,
            password
        )
        VALUES(?,?,?,?)
        """,
        (
            username,
            name,
            email,
            hashed_password,
        ),
    )

    conn.commit()
    conn.close()


# ==================================================
# Verify Login
# ==================================================

def verify_login(username, password):

    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute(
        """
        SELECT
            username,
            name,
            password
        FROM users
        WHERE username=?
        """,
        (username,),
    )

    row = c.fetchone()

    conn.close()

    if row is None:
        return None

    db_username, name, hashed_password = row

    if bcrypt.checkpw(
    password.encode("utf-8"),
    hashed_password.encode("utf-8")
    ):
        return {
            "username": db_username,
            "name": name,
        }

    return None


# ==================================================
# Remember Token
# ==================================================

def save_remember_token(username, token):

    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute(
        """
        UPDATE users
        SET remember_token=?
        WHERE username=?
        """,
        (
            token,
            username,
        ),
    )

    conn.commit()
    conn.close()


def get_user_by_token(token):

    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute(
        """
        SELECT
            username,
            name
        FROM users
        WHERE remember_token=?
        """,
        (token,),
    )

    row = c.fetchone()

    conn.close()

    if row:
        return {
            "username": row[0],
            "name": row[1],
        }

    return None


def clear_remember_token(username):

    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute(
        """
        UPDATE users
        SET remember_token=NULL
        WHERE username=?
        """,
        (username,),
    )

    conn.commit()
    conn.close()