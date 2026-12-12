"""Subject management use cases (SRS 4.5 FR19)."""
from app.models.subject import Subject
from app.repositories.subject_repository import SubjectRepository


class SubjectService:
    @staticmethod
    def list_subjects():
        return SubjectRepository.list_with_counts()

    @staticmethod
    def add_subject(name):
        clean, error = Subject.validate_name(name)
        if error:
            return None, error
        existing = SubjectRepository.find_by_name(clean)
        if existing is not None:
            return None, 'A subject called "%s" already exists.' % existing.name
        subject_id = SubjectRepository.create(clean)
        return SubjectRepository.find_by_id(subject_id), None

    @staticmethod
    def edit_subject(subject_id, name):
        subject = SubjectRepository.find_by_id(subject_id)
        if subject is None:
            return None, "That subject no longer exists."
        clean, error = Subject.validate_name(name)
        if error:
            return None, error
        existing = SubjectRepository.find_by_name(clean)
        if existing is not None and existing.subject_id != subject.subject_id:
            return None, 'Another subject is already called "%s".' % existing.name
        SubjectRepository.rename(subject_id, clean)
        return SubjectRepository.find_by_id(subject_id), None
