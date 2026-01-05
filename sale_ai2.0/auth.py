from flask import session, redirect, url_for
import sqlite3
from datetime import datetime, timedelta

DB_NAME = "users.db"

# ---------- DATABASE ----------
def get_db():
    return sqlite3.connect(DB_NAME, check_same_thread=False)

def init_db():
    conn = get_db()
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        role TEXT,
        trial_end TEXT,
        is_paid INTEGER DEFAULT 0
    )
    """)
    conn.commit()
    conn.close()


# ---------- LOGIN ----------
def login_user(username, password):
    conn = get_db()
    c = conn.cursor()
    c.execute(
        "SELECT * FROM users WHERE username=? AND password=?",
        (username, password)
    )
    user = c.fetchone()
    conn.close()

    if user:
        session["user_id"] = user[0]
        return True
    return False


# ---------- CURRENT USER ----------
def get_current_user():
    if "user_id" not in session:
        return None

    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE id=?", (session["user_id"],))
    row = c.fetchone()
    conn.close()

    if not row:
        return None

    return {
        "id": row[0],
        "username": row[1],
        "role": row[3],
        "trial_end": row[4],
        "is_paid": bool(row[5])
    }


# ---------- TRIAL CHECK ----------
def is_trial_active(user):
    if user["role"] in ["admin", "viewer"]:
        return True

    if user["is_paid"]:
        return True

    if not user["trial_end"]:
        return False

    return datetime.now() <= datetime.fromisoformat(user["trial_end"])


# ---------- START TRIAL ----------
def start_trial(user_id):
    trial_end = datetime.now() + timedelta(days=7)
    conn = get_db()
    c = conn.cursor()
    c.execute(
        "UPDATE users SET trial_end=? WHERE id=?",
        (trial_end.isoformat(), user_id)
    )
    conn.commit()
    conn.close()