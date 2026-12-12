"""Subject domain class (SRS 10.2): categorises study resources."""
import re


class Subject:
    def __init__(self, subject_id=None, name="", resource_count=0):
        self.subject_id = subject_id
        self.name = name
        self.resource_count = resource_count

    @classmethod
    def from_row(cls, row):
        if row is None:
            return None
        keys = row.keys()
        count = row["resource_count"] if "resource_count" in keys else 0
        return cls(row["subject_id"], row["name"], count)

    @staticmethod
    def validate_name(name, max_length=100):
        name = (name or "").strip()
        if not name:
            return None, "Subject name is required."
        if len(name) > max_length:
            return None, "Subject name must be %d characters or fewer." % max_length
        if not re.search(r"[A-Za-z0-9]", name):
            return None, "Subject name must contain letters or numbers."
        return name, None
