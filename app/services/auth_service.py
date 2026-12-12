"""Authentication use cases: register, login, logout (SRS 4.5 / FR17)."""
import re

from config import Config
from app.models.user import User
from app.repositories.user_repository import UserRepository

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")


class AuthService:
    @staticmethod
    def load_user(user_id):
        return UserRepository.find_by_id(user_id)

    @staticmethod
    def authenticate(email, password):
        """Return ``(user, error)``. The error is safe to show to the user."""
        email = (email or "").strip()
        password = password or ""
        if not email or not password:
            return None, "Enter your email and password."

        user = UserRepository.find_by_email(email)
        if user is None or not user.check_password(password):
            # Same message for both cases: never reveal which emails exist.
            return None, "That email and password do not match an account."
        if not user.is_active:
            return None, "This account has been deactivated. Contact the course administrator."
        return user, None

    @staticmethod
    def register(name, email, password):
        """Validate and create a Student account. Returns ``(user, errors)``."""
        errors = {}
        name = (name or "").strip()
        email = (email or "").strip()
        password = password or ""

        if not name:
            errors["name"] = "Your full name is required."
        elif len(name) > Config.NAME_MAX:
            errors["name"] = "Name must be %d characters or fewer." % Config.NAME_MAX

        if not email:
            errors["email"] = "Email is required."
        elif len(email) > Config.EMAIL_MAX:
            errors["email"] = "Email must be %d characters or fewer." % Config.EMAIL_MAX
        elif not EMAIL_RE.match(email):
            errors["email"] = "Enter a valid email address, like name@university.edu.eg"
        elif UserRepository.email_exists(email):
            errors["email"] = "An account with this email already exists. Try logging in."

        if not password:
            errors["password"] = "Password is required."
        elif len(password) < Config.PASSWORD_MIN:
            errors["password"] = "Use at least %d characters." % Config.PASSWORD_MIN
        elif len(password) > 128:
            errors["password"] = "Password must be 128 characters or fewer."

        if errors:
            return None, errors

        student = User(
            user_id=None,
            name=name,
            email=email,
            password_hash="",
            role="Student",
            is_active=True,
            created_at=None,
        )
        student.set_password(password)
        user_id = UserRepository.create(name, email, student.password_hash, role="Student")
        return UserRepository.find_by_id(user_id), {}
