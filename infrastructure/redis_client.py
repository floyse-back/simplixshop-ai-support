from redis.asyncio import Redis

from infrastructure.exceptions import DataStoreError
from shared.config.config import REDIS_URL


def create_redis_client() -> Redis:
    return Redis.from_url(REDIS_URL, decode_responses=True)


async def verify_redis_connection(redis: Redis) -> None:
    try:
        await redis.ping()
    except Exception as error:
        raise DataStoreError("Unable to connect to Redis") from error
