"""In-app notifications panel (SRS 4.2 FR10, UI item 27)."""
from flask import Blueprint, g, redirect, render_template, url_for

from app.security import student_required
from app.services.notification_service import NotificationService

notifications_bp = Blueprint("notifications", __name__)


@notifications_bp.route("/notifications")
@student_required
def list_notifications():
    items = NotificationService.view_notifications(g.user.user_id)
    unread = sum(1 for n in items if not n.is_read)
    return render_template("student/notifications.html", notifications=items, unread=unread)


@notifications_bp.route("/notifications/<int:notification_id>/read", methods=["POST"])
@student_required
def mark_read(notification_id):
    NotificationService.mark_read(notification_id, g.user.user_id)
    return redirect(url_for("notifications.list_notifications"))


@notifications_bp.route("/notifications/read-all", methods=["POST"])
@student_required
def mark_all_read():
    NotificationService.mark_all_read(g.user.user_id)
    return redirect(url_for("notifications.list_notifications"))
