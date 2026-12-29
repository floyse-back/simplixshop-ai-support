from core.services.users_service import UsersService
from infrastructure.logger.logger import get_logger
from shared.depends.infrastructure.ai_manager import get_ai_manager
from shared.depends.infrastructure.ai_manager import get_embedding_manager
from shared.depends.infrastructure.repositories import (
    get_knowledge_repository,
    get_users_repository,
)


def get_users_service() -> UsersService:
    return UsersService(
        users_repository=get_users_repository(),
        ai_manager=get_ai_manager(),
        embedding_manager=get_embedding_manager(),
        knowledge_repository=get_knowledge_repository(),
        logger=get_logger(__name__),
    )