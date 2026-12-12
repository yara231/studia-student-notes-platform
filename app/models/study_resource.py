"""StudyResource domain class (SRS 10.2): a text note or an external link."""
import re

from config import Config

TYPE_NOTE = "text_note"
TYPE_LINK = "link"
TYPE_LABELS = {TYPE_NOTE: "Text note", TYPE_LINK: "External link"}

STATUS_PENDING = "pending"
STATUS_APPROVED = "approved"
STATUS_REJECTED = "rejected"
STATUS_LABELS = {
    STATUS_PENDING: "Pending review",
    STATUS_APPROVED: "Approved",
    STATUS_REJECTED: "Rejected",
}


class StudyResource:
    def __init__(
        self,
        resource_id=None,
        title="",
        description="",
        resource_type=TYPE_NOTE,
        content=None,
        url=None,
        status=STATUS_PENDING,
        rejection_reason=None,
        submitted_at=None,
        reviewed_at=None,
        submitted_by=None,
        reviewed_by=None,
        subject_id=None,
        # joined, read-only extras used by the views
        subject_name=None,
        submitter_name=None,
        reviewer_name=None,
        favorite_count=0,
        is_favorite=False,
    ):
        self.resource_id = resource_id
        self.title = title
        self.description = description
        self.resource_type = resource_type
        self.content = content
        self.url = url
        self.status = status
        self.rejection_reason = rejection_reason
        self.submitted_at = submitted_at
        self.reviewed_at = reviewed_at
        self.submitted_by = submitted_by
        self.reviewed_by = reviewed_by
        self.subject_id = subject_id
        self.subject_name = subject_name
        self.submitter_name = submitter_name
        self.reviewer_name = reviewer_name
        self.favorite_count = favorite_count
        self.is_favorite = is_favorite

    @classmethod
    def from_row(cls, row):
        if row is None:
            return None
        keys = set(row.keys())

        def extra(key, default=None):
            return row[key] if key in keys else default

        return cls(
            resource_id=row["resource_id"],
            title=row["title"],
            description=row["description"],
            resource_type=row["resource_type"],
            content=row["content"],
            url=row["url"],
            status=row["status"],
            rejection_reason=row["rejection_reason"],
            submitted_at=row["submitted_at"],
            reviewed_at=row["reviewed_at"],
            submitted_by=row["submitted_by"],
            reviewed_by=row["reviewed_by"],
            subject_id=row["subject_id"],
            subject_name=extra("subject_name"),
            submitter_name=extra("submitter_name"),
            reviewer_name=extra("reviewer_name"),
            favorite_count=extra("favorite_count", 0) or 0,
            is_favorite=bool(extra("is_favorite", 0)),
        )

    # -- presentation helpers ---------------------------------------------
    @property
    def type_label(self):
        return TYPE_LABELS.get(self.resource_type, self.resource_type)

    @property
    def status_label(self):
        return STATUS_LABELS.get(self.status, self.status)

    @property
    def is_note(self):
        return self.resource_type == TYPE_NOTE

    @property
    def is_approved(self):
        return self.status == STATUS_APPROVED

    @property
    def link_domain(self):
        if not self.url:
            return ""
        match = re.match(r"https?://([^/]+)", self.url)
        return match.group(1).replace("www.", "") if match else ""

    # -- SRS 10.2 operations ----------------------------------------------
    def validate(self, subject_ids=None):
        """Return ``{field: message}`` for every rule the resource breaks."""
        errors = {}
        title = (self.title or "").strip()
        description = (self.description or "").strip()

        if not title:
            errors["title"] = "Title is required."
        elif len(title) > Config.TITLE_MAX:
            errors["title"] = "Title must be %d characters or fewer (currently %d)." % (
                Config.TITLE_MAX,
                len(title),
            )

        if not description:
            errors["description"] = "Description is required."
        elif len(description) > Config.DESCRIPTION_MAX:
            errors["description"] = (
                "Description must be %d characters or fewer (currently %d)."
                % (Config.DESCRIPTION_MAX, len(description))
            )

        if self.resource_type not in (TYPE_NOTE, TYPE_LINK):
            errors["resource_type"] = "Choose a resource type."

        if subject_ids is not None:
            if not self.subject_id:
                errors["subject_id"] = "Choose the subject this resource belongs to."
            elif int(self.subject_id) not in subject_ids:
                errors["subject_id"] = "That subject does not exist any more. Pick another."

        if self.resource_type == TYPE_NOTE:
            content = (self.content or "").strip()
            if not content:
                errors["content"] = "Write the note you want to share."
            elif len(content) > Config.NOTE_MAX:
                errors["content"] = (
                    "A text note is limited to %d characters (currently %d)."
                    % (Config.NOTE_MAX, len(content))
                )
        elif self.resource_type == TYPE_LINK:
            url = (self.url or "").strip()
            if not url:
                errors["url"] = "Paste the link you want to share."
            elif len(url) > Config.URL_MAX:
                errors["url"] = "Links must be %d characters or fewer." % Config.URL_MAX
            elif not re.match(r"^https?://[^\s/]+\.[^\s]+", url):
                errors["url"] = "Enter a full link starting with http:// or https://"

        return errors

    def update_status(self, status, reason=None, reviewer_id=None, reviewed_at=None):
        """Change the moderation state (SRS: updateStatus)."""
        if status not in STATUS_LABELS:
            raise ValueError("Unknown status: %s" % status)
        clean_reason = (reason or "").strip()
        if status == STATUS_REJECTED and not clean_reason:
            raise ValueError("A rejection needs a reason.")
        self.status = status
        self.rejection_reason = clean_reason if status == STATUS_REJECTED else None
        self.reviewed_by = reviewer_id
        self.reviewed_at = reviewed_at
