from typing import Optional

from core.dto.models import UsersDTO, UsersContextDTO
from shared.interfaces.logger import ILogger
from shared.interfaces.repositories.users_repository import IUsersRepository


class CreateUserUseCase():
    def __init__(self, users_repository: IUsersRepository, logger: ILogger):
        self.users_repository = users_repository
        self.logger = logger

    async def execute(
        self,
        session,
        user_id: int,
        username: Optional[str] = None,
    ) -> bool:
        try:
            existing_user = await self.users_repository.get_user(
                session=session,
                user_id=user_id,
                is_context=False,
            )
            if existing_user is not None:
                await self.users_repository.update_username(
                    session=session,
                    user_id=user_id,
                    username=username,
                )
                return True
            await self.users_repository.create_user(
                session=session,
                user_model=self.create_user_model(
                    user_id=user_id,
                    username=username,
                ),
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