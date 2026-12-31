from shared.interfaces.repositories.redis_repository import IRedisRepository


class IsManagerHandoffActiveUseCase:
    def __init__(self, repository: IRedisRepository):
        self._repository = repository

    async def execute(self, user_id: int) -> bool:
        return await self._repository.is_handoff_active(user_id)
