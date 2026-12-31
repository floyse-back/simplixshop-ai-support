from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import Message, TelegramObject

from core.use_cases.buffer_user_messages_use_case import BufferUserMessagesUseCase
from core.use_cases.is_manager_handoff_active_use_case import (
    IsManagerHandoffActiveUseCase,
)
from shared.interfaces.logger import ILogger


class MessageDebounceMiddleware(BaseMiddleware):
    def __init__(
        self,
        logger: ILogger,
        buffer_user_messages: BufferUserMessagesUseCase,
        is_manager_handoff_active: IsManagerHandoffActiveUseCase,
        manager_telegram_id: int | None,
    ):
        self._logger = logger
        self._buffer_user_messages = buffer_user_messages
        self._is_manager_handoff_active = is_manager_handoff_active
        self._manager_telegram_id = manager_telegram_id

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        if not isinstance(event, Message) or event.from_user is None:
            return await handler(event, data)

        user_id = event.from_user.id
        first_token = event.text.split(maxsplit=1)[0] if event.text else ""
        command = first_token.split("@", maxsplit=1)[0]
        if (
            event.text is None
            or command.startswith("/")
            or (
                user_id == self._manager_telegram_id
                and event.reply_to_message is not None
            )
        ):
            return await handler(event, data)

        if await self._is_manager_handoff_active.execute(user_id):
            return await handler(event, data)

        messages = await self._buffer_user_messages.execute(user_id, event.text)
        if not messages:
            self._logger.debug("Buffered messages were superseded by newer activity")
            return None

        data["combined_user_message"] = "\n".join(messages)
        return await handler(event, data)
