"""Student resource use cases (SRS 4.1 and 4.3: FR1-FR5, FR11-FR13)."""
from app.models.study_resource import StudyResource
from app.repositories.resource_repository import ResourceRepository
from app.repositories.subject_repository import SubjectRepository


class ResourceService:
    @staticmethod
    def submit_resource(student_id, form):
        """Validate and store a new submission. Returns ``(resource, errors)``."""
        resource = StudyResource(
            title=(form.get("title") or "").strip(),
            description=(form.get("description") or "").strip(),
            resource_type=(form.get("resource_type") or "").strip(),
            content=(form.get("content") or "").strip(),
            url=(form.get("url") or "").strip(),
            subject_id=form.get("subject_id") or None,
            submitted_by=student_id,
        )
        errors = resource.validate(SubjectRepository.all_ids())
        if errors:
            return resource, errors

        resource_id = ResourceRepository.create(resource)
        return ResourceRepository.find_by_id(resource_id, student_id), {}

    @staticmethod
    def browse(viewer_id, keyword=None, subject_id=None, resource_type=None):
        keyword = (keyword or "").strip()
        subject_id = (subject_id or "").strip()
        resource_type = (resource_type or "").strip()
        results = ResourceRepository.search_approved(
            viewer_id,
            keyword=keyword or None,
            subject_id=subject_id or None,
            resource_type=resource_type or None,
        )
        filters = {
            "keyword": keyword,
            "subject_id": subject_id,
            "resource_type": resource_type,
            "is_filtered": bool(keyword or subject_id or resource_type),
        }
        return results, filters

    @staticmethod
    def view_resource_details(viewer_id, resource_id, viewer_is_admin=False):
        """Approved resources are public; anything else is only visible to its
        author or to an admin."""
        resource = ResourceRepository.find_by_id(resource_id, viewer_id)
        if resource is None:
            return None
        if resource.is_approved or viewer_is_admin or resource.submitted_by == viewer_id:
            return resource
        return None

    @staticmethod
    def view_my_submissions(student_id):
        return ResourceRepository.list_by_submitter(student_id, student_id)

    @staticmethod
    def subjects():
        return SubjectRepository.list_with_counts()

    @staticmethod
    def counts_by_status():
        return ResourceRepository.counts_by_status()
