from core.dto.models import UsersContextDTO
from core.exceptions import InvalidUserContextError
from core.use_cases.get_users_use_case import GetUsersUseCase
from shared.interfaces.repositories.users_repository import IUsersRepository


class GetUserConversationUseCase:
    def __init__(self, users_repository: IUsersRepository):
        self._get_user = GetUsersUseCase(users_repository)

    async def execute(self, session, user_id: int) -> UsersContextDTO:
        user = await self._get_user.execute(session=session, user_id=user_id)
        if not isinstance(user.context, UsersContextDTO):
            raise InvalidUserContextError("User record has no persisted context")
        return user.context
