from core.dto.models import UsersContextDTO
from shared.interfaces.repositories.users_repository import IUsersRepository


class UpdateContextUserUseCase:
    def __init__(self, users_repository: IUsersRepository):
        self.users_repository = users_repository

    async def execute(self, session, context: UsersContextDTO) -> None:
        await self.users_repository.update_user_context(
            context=context,
            session=session,
        )
