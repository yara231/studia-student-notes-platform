"""Data access for the Subjects table (SRS 9.2, Table 2)."""
from app.db import execute, query_all, query_one
from app.models.subject import Subject


class SubjectRepository:
    @staticmethod
    def list_with_counts():
        rows = query_all(
            """
            SELECT s.subject_id, s.name,
                   (SELECT COUNT(*) FROM study_resources r
                     WHERE r.subject_id = s.subject_id AND r.status = 'approved') AS resource_count
            FROM subjects s
            ORDER BY s.name COLLATE NOCASE
            """
        )
        return [Subject.from_row(r) for r in rows]

    @staticmethod
    def list_all():
        return SubjectRepository.list_with_counts()

    @staticmethod
    def find_by_id(subject_id):
        row = query_one("SELECT * FROM subjects WHERE subject_id = ?", (subject_id,))
        return Subject.from_row(row)

    @staticmethod
    def find_by_name(name):
        row = query_one("SELECT * FROM subjects WHERE lower(name) = lower(?)", ((name or "").strip(),))
        return Subject.from_row(row)

    @staticmethod
    def all_ids():
        return {row["subject_id"] for row in query_all("SELECT subject_id FROM subjects")}

    @staticmethod
    def create(name):
        return execute("INSERT INTO subjects (name) VALUES (?)", (name.strip(),))

    @staticmethod
    def rename(subject_id, name):
        execute("UPDATE subjects SET name = ? WHERE subject_id = ?", (name.strip(), subject_id))
