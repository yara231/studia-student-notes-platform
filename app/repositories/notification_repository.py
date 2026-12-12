"""Data access for the notifications table (SRS 9.2, Table 5)."""
from app.db import execute, now_str, query_all, query_one
from app.models.notification import Notification


class NotificationRepository:
    @staticmethod
    def create(user_id, resource_id, message):
        return execute(
            "INSERT INTO notifications (user_id, resource_id, message, is_read, created_at)"
            " VALUES (?, ?, ?, 0, ?)",
            (user_id, resource_id, message, now_str()),
        )

    @staticmethod
    def list_for_user(user_id, limit=50):
        rows = query_all(
            """
            SELECT n.*, r.title AS resource_title, r.status AS resource_status
            FROM notifications n
            JOIN study_resources r ON r.resource_id = n.resource_id
            WHERE n.user_id = ?
            ORDER BY n.is_read ASC, n.created_at DESC, n.notification_id DESC
            LIMIT ?
            """,
            (user_id, int(limit)),
        )
        return [Notification.from_row(r) for r in rows]

    @staticmethod
    def unread_count(user_id):
        row = query_one(
            "SELECT COUNT(*) AS n FROM notifications WHERE user_id = ? AND is_read = 0",
            (user_id,),
        )
        return row["n"] if row else 0

    @staticmethod
    def mark_read(notification_id, user_id):
        execute(
            "UPDATE notifications SET is_read = 1 WHERE notification_id = ? AND user_id = ?",
            (notification_id, user_id),
        )

    @staticmethod
    def mark_all_read(user_id):
        execute("UPDATE notifications SET is_read = 1 WHERE user_id = ?", (user_id,))
