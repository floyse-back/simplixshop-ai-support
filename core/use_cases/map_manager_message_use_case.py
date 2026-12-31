from shared.interfaces.repositories.redis_repository import IRedisRepository


class MapManagerMessageUseCase:
    def __init__(self, repository: IRedisRepository):
        self._repository = repository

    async def execute(
        self,
        manager_message_id: int,
        user_id: int,
        *,
        activate_handoff: bool = False,
    ) -> None:
        await self._repository.map_manager_message(
            manager_message_id,
            user_id,
            activate_handoff=activate_handoff,
        )
