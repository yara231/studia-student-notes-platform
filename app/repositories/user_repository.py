"""Data access for the Users table (SRS 9.2, Table 1)."""
from app.db import execute, now_str, query_all, query_one
from app.models.user import User


class UserRepository:
    @staticmethod
    def find_by_id(user_id):
        row = query_one("SELECT * FROM users WHERE user_id = ?", (user_id,))
        return User.from_row(row)

    @staticmethod
    def find_by_email(email):
        """Case-insensitive lookup: emails are unique regardless of case."""
        row = query_one("SELECT * FROM users WHERE lower(email) = lower(?)", ((email or "").strip(),))
        return User.from_row(row)

    @staticmethod
    def email_exists(email):
        return UserRepository.find_by_email(email) is not None

    @staticmethod
    def create(name, email, password_hash, role="Student"):
        return execute(
            "INSERT INTO users (name, email, password_hash, role, is_active, created_at)"
            " VALUES (?, ?, ?, ?, 1, ?)",
            (name, email, password_hash, role, now_str()),
        )

    @staticmethod
    def set_active(user_id, is_active):
        execute(
            "UPDATE users SET is_active = ? WHERE user_id = ?",
            (1 if is_active else 0, user_id),
        )

    @staticmethod
    def list_with_stats():
        return query_all(
            """
            SELECT u.*,
                   (SELECT COUNT(*) FROM study_resources r WHERE r.submitted_by = u.user_id) AS submissions,
                   (SELECT COUNT(*) FROM study_resources r
                     WHERE r.submitted_by = u.user_id AND r.status = 'approved') AS approved
            FROM users u
            ORDER BY (u.role = 'Admin') DESC, u.name COLLATE NOCASE
            """
        )

    @staticmethod
    def count():
        row = query_one("SELECT COUNT(*) AS n FROM users")
        return row["n"] if row else 0
