"""Application factory.

create_app() wires the layers together: controllers (blueprints) -> services ->
repositories -> SQLite. The database is created and seeded on first run.
"""
import os
from datetime import datetime

from flask import Flask, flash, g, redirect, render_template, request, session, url_for

from config import Config
from app.db import close_db, ensure_database
from app.security import csrf_is_valid, csrf_token


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def create_app():
    app = Flask(
        __name__,
        template_folder=os.path.join(BASE_DIR, "templates"),
        static_folder=os.path.join(BASE_DIR, "static"),
    )
    app.config.from_object(Config)

    ensure_database()

    from app.controllers.admin_controller import admin_bp
    from app.controllers.auth_controller import auth_bp
    from app.controllers.favorite_controller import favorites_bp
    from app.controllers.main_controller import main_bp
    from app.controllers.notification_controller import notifications_bp
    from app.controllers.student_controller import student_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(favorites_bp)
    app.register_blueprint(notifications_bp)
    app.register_blueprint(admin_bp)

    app.teardown_appcontext(close_db)

    # -- per-request authentication ---------------------------------------
    @app.before_request
    def load_signed_in_user():
        from app.services.auth_service import AuthService

        g.user = None
        user_id = session.get("user_id")
        if user_id is None:
            return None

        user = AuthService.load_user(user_id)
        if user is None or not user.is_active:
            # An admin may have deactivated the account while the session was
            # open: end the session on the very next request.
            session.clear()
            if request.endpoint in ("static", None):
                return None
            flash("Your session ended because this account is no longer active.", "warning")
            return redirect(url_for("auth.login"))

        g.user = user
        return None

    @app.before_request
    def protect_against_csrf():
        if request.method == "POST" and not csrf_is_valid():
            return (
                render_template(
                    "errors/error.html",
                    code=400,
                    title="Your session expired",
                    message="The form was not submitted because its security token was missing or out of date. Please go back, refresh the page and try again.",
                ),
                400,
            )
        return None

    # -- template helpers --------------------------------------------------
    app.jinja_env.globals["csrf_token"] = csrf_token

    @app.context_processor
    def inject_globals():
        from app.services.notification_service import NotificationService

        unread = 0
        user = g.get("user")
        if user is not None and user.is_student:
            unread = NotificationService.unread_count(user.user_id)
        return {"current_user": user, "unread_notifications": unread}

    @app.template_filter("nice_date")
    def nice_date(value):
        dt = _parse(value)
        if dt is None:
            return ""
        return dt.strftime("%d %b %Y")

    @app.template_filter("short_date")
    def short_date(value):
        dt = _parse(value)
        if dt is None:
            return ""
        return dt.strftime("%d %b, %H:%M")

    @app.template_filter("timeago")
    def timeago(value):
        dt = _parse(value)
        if dt is None:
            return ""
        delta = datetime.now() - dt
        seconds = int(delta.total_seconds())
        if seconds < 60:
            return "just now"
        if seconds < 3600:
            minutes = seconds // 60
            return "%d min ago" % minutes if minutes > 1 else "1 min ago"
        if seconds < 86400:
            hours = seconds // 3600
            return "%d hours ago" % hours if hours > 1 else "1 hour ago"
        days = seconds // 86400
        if days == 1:
            return "yesterday"
        if days < 30:
            return "%d days ago" % days
        months = days // 30
        if months < 12:
            return "%d months ago" % months if months > 1 else "1 month ago"
        years = days // 365
        return "%d years ago" % years if years > 1 else "1 year ago"

    # -- error pages -------------------------------------------------------
    @app.errorhandler(400)
    def bad_request(error):
        return (
            render_template(
                "errors/error.html",
                code=400,
                title="Something was missing",
                message="That request could not be processed. Go back and try again.",
            ),
            400,
        )

    @app.errorhandler(403)
    def forbidden(error):
        return (
            render_template(
                "errors/error.html",
                code=403,
                title="You do not have access to this page",
                message="This area belongs to a different role. Sign in with an account that has permission, or head back to the resources.",
            ),
            403,
        )

    @app.errorhandler(404)
    def not_found(error):
        return (
            render_template(
                "errors/error.html",
                code=404,
                title="We could not find that page",
                message="The link may be out of date, or the resource may have been removed.",
            ),
            404,
        )

    @app.errorhandler(500)
    def server_error(error):
        return (
            render_template(
                "errors/error.html",
                code=500,
                title="Something went wrong",
                message="The page could not be loaded. Go back and try again.",
            ),
            500,
        )

    return app


def _parse(value):
    if not value:
        return None
    if isinstance(value, datetime):
        return value
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(str(value), fmt)
        except (ValueError, TypeError):
            continue
    return None
