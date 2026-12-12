"""Session, CSRF and role helpers.

Every POST is checked against a per-session CSRF token, every protected route
checks the signed-in user, and role-specific routes check the role on the
server (not only in the navigation).
"""
import secrets
from functools import wraps

from flask import abort, flash, g, redirect, request, session, url_for

CSRF_SESSION_KEY = "_csrf_token"


def csrf_token():
    token = session.get(CSRF_SESSION_KEY)
    if not token:
        token = secrets.token_urlsafe(32)
        session[CSRF_SESSION_KEY] = token
    return token


def csrf_is_valid():
    token = session.get(CSRF_SESSION_KEY)
    sent = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token")
    if not token or not sent:
        return False
    return secrets.compare_digest(str(token), str(sent))


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.get("user") is None:
            flash("Please log in to continue.", "info")
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)

    return wrapped


def role_required(*roles):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            user = g.get("user")
            if user is None:
                flash("Please log in to continue.", "info")
                return redirect(url_for("auth.login"))
            if user.role not in roles:
                abort(403)
            return view(*args, **kwargs)

        return wrapped

    return decorator


def student_required(view):
    return role_required("Student")(view)


def admin_required(view):
    return role_required("Admin")(view)


def safe_next(target, fallback):
    """Only follow local redirect targets, never an external URL."""
    if target and target.startswith("/") and not target.startswith("//"):
        return target
    return fallback
