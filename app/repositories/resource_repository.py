"""Data access for the study_resources table (SRS 9.2, Table 3).

Every query is parameterised. The only string that is ever concatenated into
SQL is our own static ``ORDER BY`` clause.
"""
from app.db import execute, now_str, query_all, query_one
from app.models.study_resource import StudyResource

BASE_SELECT = """
SELECT r.*,
       s.name AS subject_name,
       u.name AS submitter_name,
       rv.name AS reviewer_name,
       (SELECT COUNT(*) FROM favorites f WHERE f.resource_id = r.resource_id) AS favorite_count,
       (SELECT COUNT(*) FROM favorites f2
         WHERE f2.resource_id = r.resource_id AND f2.user_id = ?) AS is_favorite
FROM study_resources r
JOIN subjects s ON s.subject_id = r.subject_id
JOIN users u ON u.user_id = r.submitted_by
LEFT JOIN users rv ON rv.user_id = r.reviewed_by
"""


def like_pattern(term):
    """Turn a user search term into a LIKE pattern where % and _ are literal."""
    escaped = (
        term.replace("\\", "\\\\")
        .replace("%", "\\%")
        .replace("_", "\\_")
    )
    return "%" + escaped + "%"


class ResourceRepository:
    @staticmethod
    def find_by_id(resource_id, viewer_id=0):
        row = query_one(BASE_SELECT + " WHERE r.resource_id = ?", (viewer_id, resource_id))
        return StudyResource.from_row(row)

    @staticmethod
    def create(resource):
        return execute(
            """
            INSERT INTO study_resources
                (title, description, resource_type, content, url, status,
                 submitted_at, submitted_by, subject_id)
            VALUES (?, ?, ?, ?, ?, 'pending', ?, ?, ?)
            """,
            (
                resource.title.strip(),
                resource.description.strip(),
                resource.resource_type,
                (resource.content or "").strip() or None,
                (resource.url or "").strip() or None,
                now_str(),
                resource.submitted_by,
                resource.subject_id,
            ),
        )

    @staticmethod
    def search_approved(viewer_id, keyword=None, subject_id=None, resource_type=None, limit=60):
        """Approved resources matching the keyword, subject and type filters."""
        sql = BASE_SELECT + " WHERE r.status = 'approved'"
        params = [viewer_id]

        if keyword:
            sql += " AND (r.title LIKE ? ESCAPE '\\' OR r.description LIKE ? ESCAPE '\\')"
            pattern = like_pattern(keyword)
            params.extend([pattern, pattern])
        if subject_id:
            sql += " AND r.subject_id = ?"
            params.append(int(subject_id))
        if resource_type in ("text_note", "link"):
            sql += " AND r.resource_type = ?"
            params.append(resource_type)

        sql += " ORDER BY r.submitted_at DESC, r.resource_id DESC LIMIT ?"
        params.append(int(limit))
        return [StudyResource.from_row(r) for r in query_all(sql, tuple(params))]

    @staticmethod
    def list_by_submitter(user_id, viewer_id=None):
        rows = query_all(
            BASE_SELECT + " WHERE r.submitted_by = ? ORDER BY r.submitted_at DESC, r.resource_id DESC",
            (viewer_id if viewer_id is not None else user_id, user_id),
        )
        return [StudyResource.from_row(r) for r in rows]

    @staticmethod
    def list_pending(viewer_id):
        rows = query_all(
            BASE_SELECT + " WHERE r.status = 'pending' ORDER BY r.submitted_at ASC, r.resource_id ASC",
            (viewer_id,),
        )
        return [StudyResource.from_row(r) for r in rows]

    @staticmethod
    def list_reviewed(viewer_id, limit=40):
        rows = query_all(
            BASE_SELECT
            + " WHERE r.status IN ('approved', 'rejected')"
            + " ORDER BY r.reviewed_at DESC, r.resource_id DESC LIMIT ?",
            (viewer_id, int(limit)),
        )
        return [StudyResource.from_row(r) for r in rows]

    @staticmethod
    def set_review(resource_id, status, reason, reviewer_id):
        execute(
            """
            UPDATE study_resources
               SET status = ?, rejection_reason = ?, reviewed_by = ?, reviewed_at = ?
             WHERE resource_id = ?
            """,
            (status, reason, reviewer_id, now_str(), resource_id),
        )

    @staticmethod
    def counts_by_status():
        rows = query_all("SELECT status, COUNT(*) AS n FROM study_resources GROUP BY status")
        counts = {"pending": 0, "approved": 0, "rejected": 0}
        for row in rows:
            counts[row["status"]] = row["n"]
        return counts

    @staticmethod
    def count_by_submitter(user_id):
        row = query_one(
            "SELECT COUNT(*) AS n FROM study_resources WHERE submitted_by = ?", (user_id,)
        )
        return row["n"] if row else 0
