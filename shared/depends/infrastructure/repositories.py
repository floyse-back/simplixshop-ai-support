from infrastructure.database.repositories.knowledge_repository import KnowledgeRepository
from infrastructure.database.repositories.users_repository import UsersRepository
from shared.interfaces.repositories.knowledge_repository import IKnowledgeRepository
from shared.interfaces.repositories.users_repository import IUsersRepository


def get_users_repository() -> IUsersRepository:
    return UsersRepository()


def get_knowledge_repository() -> IKnowledgeRepository:
    return KnowledgeRepository()
