import asyncio
import uuid

from core.exceptions import InvalidMessageDebounceIntervalError
from shared.interfaces.repositories.redis_repository import IRedisRepository


class BufferUserMessagesUseCase:
    def __init__(self, repository: IRedisRepository, debounce_seconds: int = 20):
        if debounce_seconds <= 0:
            raise InvalidMessageDebounceIntervalError(
                "Message debounce interval must be positive"
            )
        self._repository = repository
        self._debounce_seconds = debounce_seconds

    async def execute(self, user_id: int, message: str) -> list[str] | None:
        token = str(uuid.uuid4())
        await self._repository.enqueue_user_message(
            user_id=user_id,
            message=message,
            token=token,
            debounce_seconds=self._debounce_seconds,
        )
        await asyncio.sleep(self._debounce_seconds)
        return await self._repository.claim_user_messages(user_id, token)
