from collections.abc import AsyncIterator, Callable
from typing import Any, Awaitable

from aiogram import BaseMiddleware
from aiogram.types import Message, TelegramObject

from presentation.exceptions import DatabaseSessionError


class DatabaseSessionMiddleware(BaseMiddleware):
    def __init__(self, session_provider: Callable[[], AsyncIterator[Any]]):
        self._session_provider = session_provider

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        if not isinstance(event, Message) or event.text is None:
            return await handler(event, data)

        async for session in self._session_provider():
            data["session"] = session
            return await handler(event, data)

        raise DatabaseSessionError("Database session provider did not yield a session")
