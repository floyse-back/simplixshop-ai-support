from redis.asyncio import Redis

from infrastructure.exceptions import DataStoreError
from shared.interfaces.repositories.redis_repository import IRedisRepository

CLAIM_MESSAGES_SCRIPT = """
if redis.call("GET", KEYS[1]) == ARGV[1] then
    local messages = redis.call("LRANGE", KEYS[2], 0, -1)
    redis.call("DEL", KEYS[1], KEYS[2])
    return messages
end
return nil
"""

STOP_HANDOFF_SCRIPT = """
local user_id = redis.call("GET", KEYS[1])
if not user_id then
    return nil
end
local handoff_key = ARGV[1] .. user_id
local messages_key = ARGV[2] .. user_id
local message_ids = redis.call("SMEMBERS", messages_key)
for _, message_id in ipairs(message_ids) do
    redis.call("DEL", ARGV[3] .. message_id)
end
redis.call("DEL", handoff_key, messages_key, KEYS[1])
return user_id
"""


class RedisRepository(IRedisRepository):
    def __init__(self, redis: Redis):
        self._redis = redis

    @staticmethod
    def _buffer_key(user_id: int) -> str:
        return f"support:buffer:{user_id}"

    @staticmethod
    def _token_key(user_id: int) -> str:
        return f"support:buffer-token:{user_id}"

    @staticmethod
    def _handoff_key(user_id: int) -> str:
        return f"support:handoff:{user_id}"

    @staticmethod
    def _manager_message_key(message_id: int) -> str:
        return f"support:manager-message:{message_id}"

    @staticmethod
    def _manager_messages_key(user_id: int) -> str:
        return f"support:manager-messages:{user_id}"

    async def enqueue_user_message(
        self,
        user_id: int,
        message: str,
        token: str,
        debounce_seconds: int,
    ) -> None:
        try:
            ttl_seconds = max(debounce_seconds * 3, 180)
            pipeline = self._redis.pipeline(transaction=True)
            pipeline.rpush(self._buffer_key(user_id), message)
            pipeline.set(self._token_key(user_id), token, ex=ttl_seconds)
            pipeline.expire(self._buffer_key(user_id), ttl_seconds)
            await pipeline.execute()
        except Exception as error:
            raise DataStoreError("Failed to buffer a customer message") from error

    async def claim_user_messages(
        self,
        user_id: int,
        token: str,
    ) -> list[str] | None:
        try:
            messages = await self._redis.eval(
                CLAIM_MESSAGES_SCRIPT,
                2,
                self._token_key(user_id),
                self._buffer_key(user_id),
                token,
            )
        except Exception as error:
            raise DataStoreError("Failed to claim buffered customer messages") from error
        if messages is None:
            return None
        return [
            message.decode() if isinstance(message, bytes) else str(message)
            for message in messages
        ]

    async def is_handoff_active(self, user_id: int) -> bool:
        try:
            return bool(await self._redis.exists(self._handoff_key(user_id)))
        except Exception as error:
            raise DataStoreError("Failed to check manager handoff state") from error

    async def map_manager_message(
        self,
        manager_message_id: int,
        user_id: int,
        *,
        activate_handoff: bool = False,
    ) -> None:
        try:
            pipeline = self._redis.pipeline(transaction=True)
            pipeline.set(self._manager_message_key(manager_message_id), user_id)
            pipeline.sadd(self._manager_messages_key(user_id), manager_message_id)
            if activate_handoff:
                pipeline.set(self._handoff_key(user_id), "1")
            await pipeline.execute()
        except Exception as error:
            raise DataStoreError("Failed to save manager message routing") from error

    async def get_manager_message_user(self, manager_message_id: int) -> int | None:
        try:
            user_id = await self._redis.get(self._manager_message_key(manager_message_id))
        except Exception as error:
            raise DataStoreError("Failed to resolve manager message recipient") from error
        return int(user_id) if user_id is not None else None

    async def stop_handoff(self, manager_message_id: int) -> int | None:
        try:
            user_id = await self._redis.eval(
                STOP_HANDOFF_SCRIPT,
                1,
                self._manager_message_key(manager_message_id),
                "support:handoff:",
                "support:manager-messages:",
                "support:manager-message:",
            )
        except Exception as error:
            raise DataStoreError("Failed to end manager handoff") from error
        return int(user_id) if user_id is not None else None
