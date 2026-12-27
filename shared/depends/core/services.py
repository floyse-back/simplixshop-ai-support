from core.services.users_service import UsersService


def get_users_service() -> UsersService:
    return UsersService()