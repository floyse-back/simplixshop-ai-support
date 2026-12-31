from abc import ABC, abstractmethod


class IRedisRepository(ABC):
    @abstractmethod
    async def enqueue_user_message(
        self,
        user_id: int,
        message: str,
        token: str,
        debounce_seconds: int,
    ) -> None:
        raise NotImplementedError

    @abstractmethod
    async def claim_user_messages(
        self,
        user_id: int,
        token: str,
    ) -> list[str] | None:
        raise NotImplementedError

    @abstractmethod
    async def is_handoff_active(self, user_id: int) -> bool:
        raise NotImplementedError

    @abstractmethod
    async def map_manager_message(
        self,
        manager_message_id: int,
        user_id: int,
        *,
        activate_handoff: bool = False,
    ) -> None:
        raise NotImplementedError

    @abstractmethod
    async def get_manager_message_user(self, manager_message_id: int) -> int | None:
        raise NotImplementedError

    @abstractmethod
    async def stop_handoff(self, manager_message_id: int) -> int | None:
        raise NotImplementedError
