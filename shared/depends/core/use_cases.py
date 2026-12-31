from dataclasses import dataclass

from core.use_cases.buffer_user_messages_use_case import BufferUserMessagesUseCase
from core.use_cases.create_answer_use_case import CreateAnswerUseCase
from core.use_cases.create_user_use_case import CreateUserUseCase
from core.use_cases.get_manager_message_user_use_case import (
    GetManagerMessageUserUseCase,
)
from core.use_cases.get_user_conversation_use_case import (
    GetUserConversationUseCase,
)
from core.use_cases.is_manager_handoff_active_use_case import (
    IsManagerHandoffActiveUseCase,
)
from core.use_cases.map_manager_message_use_case import MapManagerMessageUseCase
from core.use_cases.record_handoff_message_use_case import (
    RecordHandoffMessageUseCase,
)
from core.use_cases.stop_manager_handoff_use_case import StopManagerHandoffUseCase
from infrastructure.logger.logger import get_logger
from shared.depends.infrastructure.ai_manager import (
    get_ai_manager,
    get_embedding_manager,
)
from shared.depends.infrastructure.repositories import (
    get_knowledge_repository,
    get_users_repository,
)
from shared.interfaces.repositories.redis_repository import IRedisRepository


@dataclass(frozen=True)
class BotUseCases:
    create_user: CreateUserUseCase
    create_answer: CreateAnswerUseCase
    get_user_conversation: GetUserConversationUseCase
    record_handoff_message: RecordHandoffMessageUseCase
    buffer_user_messages: BufferUserMessagesUseCase
    is_manager_handoff_active: IsManagerHandoffActiveUseCase
    map_manager_message: MapManagerMessageUseCase
    get_manager_message_user: GetManagerMessageUserUseCase
    stop_manager_handoff: StopManagerHandoffUseCase


def get_bot_use_cases(redis_repository: IRedisRepository) -> BotUseCases:
    users_repository = get_users_repository()
    return BotUseCases(
        create_user=CreateUserUseCase(
            users_repository=users_repository,
            logger=get_logger(__name__),
        ),
        create_answer=CreateAnswerUseCase(
            users_repository=users_repository,
            ai_manager=get_ai_manager(),
            embedding_manager=get_embedding_manager(),
            knowledge_repository=get_knowledge_repository(),
            logger=get_logger(__name__),
        ),
        get_user_conversation=GetUserConversationUseCase(users_repository),
        record_handoff_message=RecordHandoffMessageUseCase(
            users_repository=users_repository,
        ),
        buffer_user_messages=BufferUserMessagesUseCase(redis_repository),
        is_manager_handoff_active=IsManagerHandoffActiveUseCase(redis_repository),
        map_manager_message=MapManagerMessageUseCase(redis_repository),
        get_manager_message_user=GetManagerMessageUserUseCase(redis_repository),
        stop_manager_handoff=StopManagerHandoffUseCase(redis_repository),
    )
