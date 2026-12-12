"""Data access for the favorites table (SRS 9.2, Table 4)."""
from app.db import execute, now_str, query_all, query_one
from app.models.study_resource import StudyResource


class FavoriteRepository:
    @staticmethod
    def exists(user_id, resource_id):
        row = query_one(
            "SELECT 1 FROM favorites WHERE user_id = ? AND resource_id = ?",
            (user_id, resource_id),
        )
        return row is not None

    @staticmethod
    def save(user_id, resource_id):
        execute(
            "INSERT OR IGNORE INTO favorites (user_id, resource_id, added_at) VALUES (?, ?, ?)",
            (user_id, resource_id, now_str()),
        )

    @staticmethod
    def remove(user_id, resource_id):
        execute(
            "DELETE FROM favorites WHERE user_id = ? AND resource_id = ?",
            (user_id, resource_id),
        )

    @staticmethod
    def ids_for_user(user_id):
        rows = query_all("SELECT resource_id FROM favorites WHERE user_id = ?", (user_id,))
        return {row["resource_id"] for row in rows}

    @staticmethod
    def list_resources(user_id):
        rows = query_all(
            """
            SELECT r.*, s.name AS subject_name, u.name AS submitter_name,
                   f.added_at AS favorited_at,
                   (SELECT COUNT(*) FROM favorites f2 WHERE f2.resource_id = r.resource_id) AS favorite_count,
                   1 AS is_favorite
            FROM favorites f
            JOIN study_resources r ON r.resource_id = f.resource_id
            JOIN subjects s ON s.subject_id = r.subject_id
            JOIN users u ON u.user_id = r.submitted_by
            WHERE f.user_id = ? AND r.status = 'approved'
            ORDER BY f.added_at DESC
            """,
            (user_id,),
        )
        return [StudyResource.from_row(r) for r in rows]

    @staticmethod
    def count_for_user(user_id):
        row = query_one("SELECT COUNT(*) AS n FROM favorites WHERE user_id = ?", (user_id,))
        return row["n"] if row else 0
