from flask import Blueprint, g, redirect, url_for

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    if g.get("user") is None:
        return redirect(url_for("auth.login"))
    if g.user.is_admin:
        return redirect(url_for("admin.review_queue"))
    return redirect(url_for("student.browse"))


@main_bp.route("/healthz")
def healthz():
    return {"status": "ok"}
