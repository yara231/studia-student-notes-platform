"""Notification use cases (SRS 4.2 FR10, in-app notifications panel)."""
from app.repositories.notification_repository import NotificationRepository


class NotificationService:
    @staticmethod
    def send_decision(resource, status, reason=None):
        """Write the in-app notification the student sees after a decision."""
        title = resource.title
        if len(title) > 120:
            title = title[:117] + "..."
        if status == "approved":
            message = 'Your resource "%s" was approved and is now visible to all students.' % title
        else:
            message = 'Your resource "%s" was rejected. Reason: %s' % (title, reason)
        return NotificationRepository.create(resource.submitted_by, resource.resource_id, message[:500])

    @staticmethod
    def view_notifications(user_id):
        return NotificationRepository.list_for_user(user_id)

    @staticmethod
    def unread_count(user_id):
        return NotificationRepository.unread_count(user_id)

    @staticmethod
    def mark_read(notification_id, user_id):
        NotificationRepository.mark_read(notification_id, user_id)

    @staticmethod
    def mark_all_read(user_id):
        NotificationRepository.mark_all_read(user_id)
