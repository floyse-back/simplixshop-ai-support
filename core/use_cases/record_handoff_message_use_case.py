from datetime import datetime

from core.dto.models import UsersContextDTO
from core.exceptions import InvalidUserContextError
from core.use_cases.get_users_use_case import GetUsersUseCase
from core.use_cases.update_context_user_use_case import UpdateContextUserUseCase
from shared.interfaces.repositories.users_repository import IUsersRepository


class RecordHandoffMessageUseCase:
    def __init__(self, users_repository: IUsersRepository, max_history: int = 10):
        self._get_user = GetUsersUseCase(users_repository)
        self._update_context = UpdateContextUserUseCase(users_repository)
        self._max_history = max_history

    async def execute(
        self,
        *,
        user_id: int,
        message: str,
        from_manager: bool,
        session,
    ) -> None:
        user = await self._get_user.execute(session=session, user_id=user_id)
        context = user.context
        if not isinstance(context, UsersContextDTO):
            raise InvalidUserContextError("User record has no persisted context")

        history = context.chat_history
        if history is None:
            history = []
        elif not isinstance(history, list):
            raise InvalidUserContextError("User chat history must be a list or null")

        history.append(
            {
                "role": "AI" if from_manager else "user",
                "time": datetime.now().strftime("%Y-%m-%d %H:%M (%A)"),
                "message": message,
            }
        )
        context.chat_history = history[-self._max_history :]
        await self._update_context.execute(session=session, context=context)
