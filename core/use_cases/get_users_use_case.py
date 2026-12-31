from core.dto.models import transform_to_dto, UsersDTO
from core.exceptions import UserNotFoundError
from shared.interfaces.repositories.users_repository import IUsersRepository


class GetUsersUseCase:
    def __init__(self, users_repository: IUsersRepository):
        self.users_repository = users_repository

    async def execute(self, session, user_id: int) -> UsersDTO:
        user = await self.users_repository.get_user(session=session, user_id=user_id, is_context=True)
        if user is None:
            raise UserNotFoundError(f"User {user_id} was not found")

        user_model = transform_to_dto(model=UsersDTO, orm=user, dumping=False)

        return user_model