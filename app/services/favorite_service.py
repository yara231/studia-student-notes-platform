"""Favorites use cases (SRS 4.4: FR14-FR16)."""
from app.repositories.favorite_repository import FavoriteRepository
from app.repositories.resource_repository import ResourceRepository


class FavoriteService:
    @staticmethod
    def add_favorite(user_id, resource_id):
        resource = ResourceRepository.find_by_id(resource_id, user_id)
        if resource is None or not resource.is_approved:
            return False, "Only approved resources can be saved to favorites."
        FavoriteRepository.save(user_id, resource_id)
        return True, None

    @staticmethod
    def remove_favorite(user_id, resource_id):
        FavoriteRepository.remove(user_id, resource_id)
        return True, None

    @staticmethod
    def toggle(user_id, resource_id):
        """Add the resource if it is not saved, otherwise remove it."""
        if FavoriteRepository.exists(user_id, resource_id):
            FavoriteRepository.remove(user_id, resource_id)
            return False, None
        resource = ResourceRepository.find_by_id(resource_id, user_id)
        if resource is None or not resource.is_approved:
            return None, "Only approved resources can be saved to favorites."
        FavoriteRepository.save(user_id, resource_id)
        return True, None

    @staticmethod
    def view_favorites(user_id):
        return FavoriteRepository.list_resources(user_id)

    @staticmethod
    def favorite_ids(user_id):
        return FavoriteRepository.ids_for_user(user_id)
