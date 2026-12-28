from typing import Optional

from core.dto.models import transform_to_dto, UsersDTO
from shared.interfaces.repositories.users_repository import IUsersRepository


class CreateAnswerUseCase:
    def __init__(self,users_repository:IUsersRepository):
        self.users_repository = users_repository

    async def execute(self,session,user_id:int,question:str) -> Optional[str]:
        user = self.users_repository.get_user(session=session,user_id=user_id,is_context=True)
        if user is not None:
            raise ValueError("Не було знайдено!!!!")

        user_model = transform_to_dto(model=UsersDTO,orm=user,dumping=False)

        return f"This is a response to your question: {question}"