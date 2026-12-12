"""Admin review use cases (SRS 4.2: FR6-FR10)."""
from app.models.study_resource import STATUS_APPROVED, STATUS_REJECTED
from app.repositories.resource_repository import ResourceRepository
from app.services.notification_service import NotificationService


class ReviewService:
    @staticmethod
    def view_pending_resources(admin_id):
        return ResourceRepository.list_pending(admin_id)

    @staticmethod
    def inspect_resource(admin_id, resource_id):
        return ResourceRepository.find_by_id(resource_id, admin_id)

    @staticmethod
    def approve_resource(admin_id, resource_id):
        """Approve a pending resource and notify its author (FR8, FR10)."""
        resource = ResourceRepository.find_by_id(resource_id, admin_id)
        if resource is None:
            return None, "That resource no longer exists."
        if resource.status != "pending":
            return None, "This resource was already reviewed."

        resource.update_status(STATUS_APPROVED, reviewer_id=admin_id)
        ResourceRepository.set_review(resource_id, STATUS_APPROVED, None, admin_id)
        NotificationService.send_decision(resource, STATUS_APPROVED, None)
        return resource, None

    @staticmethod
    def reject_resource(admin_id, resource_id, reason):
        """Reject a pending resource with a required reason (FR9, FR10)."""
        resource = ResourceRepository.find_by_id(resource_id, admin_id)
        if resource is None:
            return None, "That resource no longer exists."
        if resource.status != "pending":
            return None, "This resource was already reviewed."

        reason = (reason or "").strip()
        if not reason:
            return None, "A rejection reason is required so the student knows what to fix."
        if len(reason) > 500:
            return None, "Keep the rejection reason to 500 characters or fewer."

        resource.update_status(STATUS_REJECTED, reason=reason, reviewer_id=admin_id)
        ResourceRepository.set_review(resource_id, STATUS_REJECTED, reason, admin_id)
        NotificationService.send_decision(resource, STATUS_REJECTED, reason)
        return resource, None

    @staticmethod
    def recent_decisions(admin_id):
        return ResourceRepository.list_reviewed(admin_id)
