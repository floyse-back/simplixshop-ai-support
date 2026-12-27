from abc import ABC, abstractmethod


class IUsersRepository(ABC):
    @abstractmethod
    async def create_user(self,session,user_id:int):
        pass

    @abstractmethod
    async def get_user(self,session):
        pass