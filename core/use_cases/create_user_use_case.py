from typing import Optional

from core.dto.models import UsersDTO, UsersContextDTO
from shared.interfaces.logger import ILogger
from shared.interfaces.repositories.users_repository import IUsersRepository


class CreateUserUseCase():
    def __init__(self, users_repository: IUsersRepository, logger: ILogger):
        self.users_repository = users_repository
        self.logger = logger

    async def execute(self, session, user_id: int) -> bool:
        try:
            await self.users_repository.create_user(
                session=session,
                user_model=self.create_user_model(user_id=user_id),
            )
        except Exception:
            self.logger.exception("Failed to create a user record")
            raise
        return True

    def create_user_model(self,user_id:int,username:Optional[str] = None,phone_number:Optional[int] = None):
        return UsersDTO(
            user_id = user_id,
            username = username,
            phone_number = phone_number,

            context=UsersContextDTO()
        )