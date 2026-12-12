"""SQLite access layer.

The database file is created, and seeded, automatically the first time the
application starts. There is no separate init step for the user to remember.
"""
import os
import sqlite3
from datetime import datetime

from flask import g

from config import Config

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    user_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT    NOT NULL,
    email         TEXT    NOT NULL,
    password_hash TEXT    NOT NULL,
    role          TEXT    NOT NULL DEFAULT 'Student' CHECK (role IN ('Student', 'Admin')),
    is_active     INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
    created_at    TEXT    NOT NULL
);
CREATE UNIQUE INDEX IF NOT EXISTS ux_users_email ON users (lower(email));

CREATE TABLE IF NOT EXISTS subjects (
    subject_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name       TEXT NOT NULL
);
CREATE UNIQUE INDEX IF NOT EXISTS ux_subjects_name ON subjects (lower(name));

CREATE TABLE IF NOT EXISTS study_resources (
    resource_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    title            TEXT    NOT NULL,
    description      TEXT    NOT NULL,
    resource_type    TEXT    NOT NULL CHECK (resource_type IN ('text_note', 'link')),
    content          TEXT,
    url              TEXT,
    status           TEXT    NOT NULL DEFAULT 'pending'
                             CHECK (status IN ('pending', 'approved', 'rejected')),
    rejection_reason TEXT,
    submitted_at     TEXT    NOT NULL,
    reviewed_at      TEXT,
    submitted_by     INTEGER NOT NULL REFERENCES users(user_id),
    reviewed_by      INTEGER REFERENCES users(user_id),
    subject_id       INTEGER NOT NULL REFERENCES subjects(subject_id)
);
CREATE INDEX IF NOT EXISTS ix_resources_status ON study_resources (status);
CREATE INDEX IF NOT EXISTS ix_resources_subject ON study_resources (subject_id);
CREATE INDEX IF NOT EXISTS ix_resources_submitter ON study_resources (submitted_by);

CREATE TABLE IF NOT EXISTS favorites (
    user_id     INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    resource_id INTEGER NOT NULL REFERENCES study_resources(resource_id) ON DELETE CASCADE,
    added_at    TEXT    NOT NULL,
    PRIMARY KEY (user_id, resource_id)
);
CREATE INDEX IF NOT EXISTS ix_favorites_resource ON favorites (resource_id);

CREATE TABLE IF NOT EXISTS notifications (
    notification_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    resource_id     INTEGER NOT NULL REFERENCES study_resources(resource_id) ON DELETE CASCADE,
    message         TEXT    NOT NULL,
    is_read         INTEGER NOT NULL DEFAULT 0 CHECK (is_read IN (0, 1)),
    created_at      TEXT    NOT NULL
);
CREATE INDEX IF NOT EXISTS ix_notifications_user ON notifications (user_id, is_read);
"""


def now_str():
    """Timestamps are stored as plain text so they behave the same on every
    Python and SQLite version (no deprecated implicit adapters)."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def connect():
    """Open a raw connection. Used by the bootstrap code and by tests."""
    os.makedirs(os.path.dirname(Config.DATABASE_PATH), exist_ok=True)
    conn = sqlite3.connect(Config.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def get_db():
    if "db" not in g:
        g.db = connect()
    return g.db


def close_db(exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def query_all(sql, params=()):
    return get_db().execute(sql, params).fetchall()


def query_one(sql, params=()):
    return get_db().execute(sql, params).fetchone()


def execute(sql, params=()):
    """Run a write statement and commit. Returns the last row id."""
    db = get_db()
    cur = db.execute(sql, params)
    db.commit()
    return cur.lastrowid


def ensure_database():
    """Create the schema and the demo data if they are missing.

    Safe to call on every start: it only seeds when the users table is empty.
    """
    created = not os.path.exists(Config.DATABASE_PATH)
    conn = connect()
    try:
        conn.executescript(SCHEMA)
        conn.commit()
        empty = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0
        if empty:
            from app.seed import seed_database

            seed_database(conn)
            conn.commit()
    finally:
        conn.close()
    return created
