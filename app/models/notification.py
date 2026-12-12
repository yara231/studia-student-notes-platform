"""Notification domain class (SRS 10.2): approval / rejection feedback."""


class Notification:
    def __init__(
        self,
        notification_id=None,
        user_id=None,
        resource_id=None,
        message="",
        is_read=False,
        created_at=None,
        resource_title=None,
        resource_status=None,
    ):
        self.notification_id = notification_id
        self.user_id = user_id
        self.resource_id = resource_id
        self.message = message
        self.is_read = bool(is_read)
        self.created_at = created_at
        self.resource_title = resource_title
        self.resource_status = resource_status

    @classmethod
    def from_row(cls, row):
        if row is None:
            return None
        keys = set(row.keys())

        def extra(key):
            return row[key] if key in keys else None

        return cls(
            notification_id=row["notification_id"],
            user_id=row["user_id"],
            resource_id=row["resource_id"],
            message=row["message"],
            is_read=row["is_read"],
            created_at=row["created_at"],
            resource_title=extra("resource_title"),
            resource_status=extra("resource_status"),
        )

    def get_details(self):
        return {
            "id": self.notification_id,
            "message": self.message,
            "resource_title": self.resource_title,
            "is_read": self.is_read,
        }
