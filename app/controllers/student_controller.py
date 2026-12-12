"""Browse, search, details, add resource, my submissions (SRS 4.1 and 4.3)."""
from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from app.security import login_required, student_required
from app.services.favorite_service import FavoriteService
from app.services.resource_service import ResourceService

student_bp = Blueprint("student", __name__)


@student_bp.route("/browse")
@login_required
def browse():
    resources, filters = ResourceService.browse(
        g.user.user_id,
        keyword=request.args.get("q", ""),
        subject_id=request.args.get("subject", ""),
        resource_type=request.args.get("type", ""),
    )
    subjects = ResourceService.subjects()
    counts = ResourceService.counts_by_status()
    return render_template(
        "student/browse.html",
        resources=resources,
        subjects=subjects,
        filters=filters,
        total_approved=counts["approved"],
    )


@student_bp.route("/resources/<int:resource_id>")
@login_required
def resource_details(resource_id):
    resource = ResourceService.view_resource_details(
        g.user.user_id, resource_id, viewer_is_admin=g.user.is_admin
    )
    if resource is None:
        abort(404)
    favorites = FavoriteService.favorite_ids(g.user.user_id) if g.user.is_student else set()
    return render_template(
        "student/resource_details.html", resource=resource, is_saved=resource_id in favorites
    )


@student_bp.route("/resources/new", methods=["GET", "POST"])
@student_required
def add_resource():
    subjects = ResourceService.subjects()
    form = {"title": "", "description": "", "subject_id": "", "resource_type": "text_note",
            "content": "", "url": ""}
    errors = {}

    if request.method == "POST":
        form = {
            "title": request.form.get("title", ""),
            "description": request.form.get("description", ""),
            "subject_id": request.form.get("subject_id", ""),
            "resource_type": request.form.get("resource_type", "text_note"),
            "content": request.form.get("content", ""),
            "url": request.form.get("url", ""),
        }
        resource, errors = ResourceService.submit_resource(g.user.user_id, form)
        if not errors:
            flash(
                'Submitted "%s". An admin will review it before it is published.' % resource.title,
                "success",
            )
            return redirect(url_for("student.my_submissions"))

    return render_template(
        "student/add_resource.html", subjects=subjects, form=form, errors=errors
    )


@student_bp.route("/my-submissions")
@student_required
def my_submissions():
    resources = ResourceService.view_my_submissions(g.user.user_id)
    summary = {
        "total": len(resources),
        "approved": sum(1 for r in resources if r.status == "approved"),
        "pending": sum(1 for r in resources if r.status == "pending"),
        "rejected": sum(1 for r in resources if r.status == "rejected"),
    }
    return render_template("student/my_submissions.html", resources=resources, summary=summary)
