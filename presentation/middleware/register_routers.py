from collections.abc import AsyncIterator, Callable
from typing import Any

from aiogram import Dispatcher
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
from presentation.handlers.manager_handler import router as manager_router
from presentation.handlers.main_handler import router as main_router
from presentation.handlers.users_handler import router as users_router
from presentation.middleware.database_session import DatabaseSessionMiddleware
from presentation.middleware.message_debounce import MessageDebounceMiddleware
from shared.interfaces.logger import ILogger


def register_routers(
    dp: Dispatcher,
    *,
    create_user_use_case: CreateUserUseCase,
    create_answer_use_case: CreateAnswerUseCase,
    get_user_conversation_use_case: GetUserConversationUseCase,
    record_handoff_message_use_case: RecordHandoffMessageUseCase,
    buffer_user_messages_use_case: BufferUserMessagesUseCase,
    is_manager_handoff_active_use_case: IsManagerHandoffActiveUseCase,
    map_manager_message_use_case: MapManagerMessageUseCase,
    get_manager_message_user_use_case: GetManagerMessageUserUseCase,
    stop_manager_handoff_use_case: StopManagerHandoffUseCase,
    manager_telegram_id: int | None,
    session_provider: Callable[[], AsyncIterator[Any]],
    logger: ILogger,
) -> None:
    dp.message.outer_middleware(
        MessageDebounceMiddleware(
            logger=logger,
            buffer_user_messages=buffer_user_messages_use_case,
            is_manager_handoff_active=is_manager_handoff_active_use_case,
            manager_telegram_id=manager_telegram_id,
        )
    )
    dp.message.middleware(DatabaseSessionMiddleware(session_provider))
    dp["create_user_use_case"] = create_user_use_case
    dp["create_answer_use_case"] = create_answer_use_case
    dp["get_user_conversation_use_case"] = get_user_conversation_use_case
    dp["record_handoff_message_use_case"] = record_handoff_message_use_case
    dp["is_manager_handoff_active_use_case"] = is_manager_handoff_active_use_case
    dp["map_manager_message_use_case"] = map_manager_message_use_case
    dp["get_manager_message_user_use_case"] = get_manager_message_user_use_case
    dp["stop_manager_handoff_use_case"] = stop_manager_handoff_use_case
    dp["logger"] = logger
    dp.include_routers(main_router)
    dp.include_routers(users_router)
    dp.include_routers(manager_router)