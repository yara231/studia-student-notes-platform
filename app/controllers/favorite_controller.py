"""Favorites list and toggle (SRS 4.4, FR14-FR16)."""
from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from app.security import safe_next, student_required
from app.services.favorite_service import FavoriteService
from app.services.resource_service import ResourceService

favorites_bp = Blueprint("favorites", __name__)


@favorites_bp.route("/favorites")
@student_required
def list_favorites():
    resources = FavoriteService.view_favorites(g.user.user_id)
    return render_template("student/favorites.html", resources=resources)


@favorites_bp.route("/favorites/<int:resource_id>/toggle", methods=["POST"])
@student_required
def toggle(resource_id):
    saved, error = FavoriteService.toggle(g.user.user_id, resource_id)
    if error:
        flash(error, "error")
    elif saved:
        flash("Saved to your favorites.", "success")
    else:
        flash("Removed from your favorites.", "info")
    return redirect(safe_next(request.form.get("next"), url_for("student.browse")))
