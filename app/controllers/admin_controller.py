"""Admin area: review queue, users, subjects (SRS 4.2 and 4.5)."""
from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from app.security import admin_required
from app.services.resource_service import ResourceService
from app.services.review_service import ReviewService
from app.services.subject_service import SubjectService
from app.services.user_admin_service import UserAdminService

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/")
@admin_required
def index():
    return redirect(url_for("admin.review_queue"))


@admin_bp.route("/review")
@admin_required
def review_queue():
    tab = request.args.get("tab", "pending")
    pending = ReviewService.view_pending_resources(g.user.user_id)
    counts = ResourceService.counts_by_status()

    selected = None
    if tab == "pending" and pending:
        wanted = request.args.get("selected", type=int)
        selected = next((r for r in pending if r.resource_id == wanted), pending[0])

    history = ReviewService.recent_decisions(g.user.user_id) if tab == "history" else []
    return render_template(
        "admin/review.html",
        pending=pending,
        selected=selected,
        history=history,
        tab=tab,
        counts=counts,
    )


@admin_bp.route("/review/<int:resource_id>/approve", methods=["POST"])
@admin_required
def approve(resource_id):
    resource, error = ReviewService.approve_resource(g.user.user_id, resource_id)
    if error:
        flash(error, "error")
    else:
        flash('Approved "%s". %s has been notified.' % (resource.title, resource.submitter_name), "success")
    return redirect(url_for("admin.review_queue"))


@admin_bp.route("/review/<int:resource_id>/reject", methods=["POST"])
@admin_required
def reject(resource_id):
    reason = request.form.get("rejection_reason", "")
    resource, error = ReviewService.reject_resource(g.user.user_id, resource_id, reason)
    if error:
        flash(error, "error")
        return redirect(url_for("admin.review_queue", selected=resource_id))
    flash('Rejected "%s". The student will see your reason.' % resource.title, "warning")
    return redirect(url_for("admin.review_queue"))


@admin_bp.route("/users")
@admin_required
def users():
    rows = UserAdminService.view_users()
    people = [dict(row) for row in rows]
    return render_template(
        "admin/users.html",
        users=people,
        active_count=sum(1 for u in people if u["is_active"]),
        inactive_count=sum(1 for u in people if not u["is_active"]),
    )


@admin_bp.route("/users/<int:user_id>/toggle", methods=["POST"])
@admin_required
def toggle_user(user_id):
    want_active = request.form.get("is_active") == "1"
    user, error = UserAdminService.set_user_active(g.user.user_id, user_id, want_active)
    if error:
        flash(error, "error")
    elif want_active:
        flash("%s can sign in again." % user.name, "success")
    else:
        flash("%s has been deactivated and signed out of any open session." % user.name, "warning")
    return redirect(url_for("admin.users"))


@admin_bp.route("/subjects")
@admin_required
def subjects():
    subject_list = SubjectService.list_subjects()
    return render_template("admin/subjects.html", subjects=subject_list)


@admin_bp.route("/subjects", methods=["POST"])
@admin_required
def add_subject():
    subject, error = SubjectService.add_subject(request.form.get("name", ""))
    if error:
        flash(error, "error")
    else:
        flash('Added subject "%s".' % subject.name, "success")
    return redirect(url_for("admin.subjects"))


@admin_bp.route("/subjects/<int:subject_id>/rename", methods=["POST"])
@admin_required
def rename_subject(subject_id):
    subject, error = SubjectService.edit_subject(subject_id, request.form.get("name", ""))
    if error:
        flash(error, "error")
    else:
        flash('Subject renamed to "%s".' % subject.name, "success")
    return redirect(url_for("admin.subjects"))
