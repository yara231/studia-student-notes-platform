"""Login, registration and logout (SRS 4.5, FR17)."""
from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for

from app.repositories.subject_repository import SubjectRepository
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService
from app.services.resource_service import ResourceService

auth_bp = Blueprint("auth", __name__)


def _stats():
    """Small numbers on the sign-in panel so it never looks like a mockup."""
    counts = ResourceService.counts_by_status()
    return {
        "resources": counts["approved"],
        "subjects": len(SubjectRepository.list_all()),
        "students": max(UserRepository.count() - 1, 0),
    }


def _landing(user):
    return url_for("admin.review_queue") if user.is_admin else url_for("student.browse")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if g.get("user") is not None:
        return redirect(_landing(g.user))

    form = {"email": ""}
    error = None

    if request.method == "POST":
        form["email"] = request.form.get("email", "").strip()
        user, error = AuthService.authenticate(form["email"], request.form.get("password", ""))
        if user is not None:
            session.clear()
            session["user_id"] = user.user_id
            session["role"] = user.role
            flash("Signed in as %s." % user.name, "success")
            return redirect(_landing(user))

    return render_template("auth/login.html", form=form, error=error, stats=_stats())


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if g.get("user") is not None:
        return redirect(_landing(g.user))

    form = {"name": "", "email": ""}
    errors = {}

    if request.method == "POST":
        form["name"] = request.form.get("name", "").strip()
        form["email"] = request.form.get("email", "").strip()
        user, errors = AuthService.register(
            form["name"], form["email"], request.form.get("password", "")
        )
        if user is not None:
            session.clear()
            session["user_id"] = user.user_id
            session["role"] = user.role
            flash("Welcome to Studia, %s. Your student account is ready." % user.name.split()[0], "success")
            return redirect(url_for("student.browse"))

    return render_template("auth/register.html", form=form, errors=errors, stats=_stats())


@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have been signed out.", "info")
    return redirect(url_for("auth.login"))
