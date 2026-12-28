from core.services.users_service import UsersService
from shared.depends.infrastructure.ai_manager import get_ai_manager
from shared.depends.infrastructure.repositories import get_users_repository


def get_users_service() -> UsersService:
    return UsersService(
        users_repository = get_users_repository(),
        ai_manager= get_ai_manager()
    )