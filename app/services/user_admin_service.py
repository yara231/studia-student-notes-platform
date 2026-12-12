"""User management use cases (SRS 4.5 FR18)."""
from app.repositories.user_repository import UserRepository


class UserAdminService:
    @staticmethod
    def view_users():
        return UserRepository.list_with_stats()

    @staticmethod
    def set_user_active(admin_id, user_id, is_active):
        """Block or restore an account. An admin cannot block their own account."""
        user = UserRepository.find_by_id(user_id)
        if user is None:
            return None, "That user no longer exists."
        if user.user_id == admin_id and not is_active:
            return None, "You cannot deactivate the account you are signed in with."
        UserRepository.set_active(user_id, is_active)
        return UserRepository.find_by_id(user_id), None
