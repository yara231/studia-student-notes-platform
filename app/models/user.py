"""User, Student and Admin domain classes (SRS 10.2).

The three classes mirror the SRS class diagram: Student and Admin inherit the
account attributes and the password helpers from User.
"""
from werkzeug.security import check_password_hash, generate_password_hash

from config import Config

ROLE_STUDENT = "Student"
ROLE_ADMIN = "Admin"


class User:
    def __init__(self, user_id, name, email, password_hash, role, is_active, created_at):
        self.user_id = user_id
        self.name = name
        self.email = email
        self.password_hash = password_hash
        self.role = role
        self.is_active = bool(is_active)
        self.created_at = created_at

    @classmethod
    def from_row(cls, row):
        if row is None:
            return None
        target = Admin if row["role"] == ROLE_ADMIN else Student
        return target(
            user_id=row["user_id"],
            name=row["name"],
            email=row["email"],
            password_hash=row["password_hash"],
            role=row["role"],
            is_active=row["is_active"],
            created_at=row["created_at"],
        )

    # -- helpers -----------------------------------------------------------
    @property
    def is_admin(self):
        return self.role == ROLE_ADMIN

    @property
    def is_student(self):
        return self.role == ROLE_STUDENT

    @property
    def initials(self):
        parts = [p for p in self.name.replace(".", " ").split() if p]
        # "Dr Salma Kamel" should read SK, not DK.
        titles = {"dr", "mr", "mrs", "ms", "miss", "eng", "prof"}
        while len(parts) > 1 and parts[0].lower() in titles:
            parts = parts[1:]
        if not parts:
            return "?"
        if len(parts) == 1:
            return parts[0][:2].upper()
        return (parts[0][0] + parts[-1][0]).upper()

    def check_password(self, raw_password):
        return check_password_hash(self.password_hash, raw_password)

    def set_password(self, raw_password):
        self.password_hash = generate_password_hash(
            raw_password, method=Config.PASSWORD_HASH_METHOD
        )

    def to_session(self):
        return {"user_id": self.user_id, "role": self.role}


class Student(User):
    """A registered student: submits, searches, bookmarks, reads notifications."""

    role_name = ROLE_STUDENT

    def __init__(self, **kwargs):
        kwargs.setdefault("role", ROLE_STUDENT)
        super().__init__(**kwargs)


class Admin(User):
    """An administrator: reviews content and manages users and subjects."""

    role_name = ROLE_ADMIN

    def __init__(self, **kwargs):
        kwargs.setdefault("role", ROLE_ADMIN)
        super().__init__(**kwargs)
