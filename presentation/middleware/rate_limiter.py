import asyncio
import math
import time
from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import Message, TelegramObject

from shared.interfaces.logger import ILogger


class RateLimitMiddleware(BaseMiddleware):
    def __init__(self, logger: ILogger, interval_seconds: int = 30):
        if interval_seconds <= 0:
            raise ValueError("Rate-limit interval must be positive")
        self._logger = logger
        self._interval_seconds = interval_seconds
        self._last_message_at: dict[int, float] = {}
        self._lock = asyncio.Lock()

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        if not isinstance(event, Message) or event.from_user is None:
            return await handler(event, data)

        user_id = event.from_user.id
        now = time.monotonic()
        async with self._lock:
            last_message_at = self._last_message_at.get(user_id)
            remaining = (
                self._interval_seconds - (now - last_message_at)
                if last_message_at is not None
                else 0
            )
            if remaining <= 0:
                self._last_message_at[user_id] = now
                if len(self._last_message_at) > 5000:
                    self._last_message_at = {
                        cached_user_id: timestamp
                        for cached_user_id, timestamp in self._last_message_at.items()
                        if now - timestamp < self._interval_seconds
                    }

        if remaining > 0:
            wait_seconds = math.ceil(remaining)
            self._logger.debug("Rate limit rejected a message")
            await event.answer(
                f"Будь ласка, зачекайте {wait_seconds} с перед наступним повідомленням."
            )
            return None

        return await handler(event, data)
