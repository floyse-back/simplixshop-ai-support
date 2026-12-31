from abc import ABC, abstractmethod
from typing import Optional

from shared.interfaces.models import UsersDTO, UsersContextDTO


class IUsersRepository(ABC):
    @abstractmethod
    async def create_user(self, session, user_model: UsersDTO) -> None:
        pass

    @abstractmethod
    async def update_user_context(self, session, context: UsersContextDTO) -> None:
        pass

    @abstractmethod
    async def update_username(
        self,
        session,
        user_id: int,
        username: Optional[str],
    ) -> None:
        pass

    @abstractmethod
    async def get_user(self,session,user_id:int,is_context:bool) -> Optional[UsersDTO]:
        pass