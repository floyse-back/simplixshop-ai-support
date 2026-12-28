from infrastructure.database.repositories.users_repository import UsersRepository


def get_users_repository():
    return UsersRepository()