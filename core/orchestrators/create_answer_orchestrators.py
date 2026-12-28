from core.dto.models import UserMessageOutput
from core.use_cases.create_message_use_case import CreateMessageUseCase
from core.use_cases.get_users_use_case import GetUsersUseCase
from core.use_cases.update_context_user_use_case import UpdateContextUserUseCase
from shared.interfaces.ia_manager import IAIManager
from shared.interfaces.repositories.users_repository import IUsersRepository


class CreateAnswerOrchestrators:
    def __init__(self,users_repository:IUsersRepository,ai_manager:IAIManager):
        self.get_users_use_case = GetUsersUseCase(
            users_repository=users_repository
        )
        self.update_context_user_use_case = UpdateContextUserUseCase(
            users_repository=users_repository,
        )
        self.create_message_use_case = CreateMessageUseCase(
            ai_manager=ai_manager
        )

    async def execute(self,user_id:int,message:str,session):
        print("Я тут нахуй")
        user = await self.get_users_use_case.execute(
            session=session,
            user_id=user_id,
        )
        print("Start Create Message")
        message = await self.create_message_use_case.execute(prompt=message,system_prompt="N",output_model=UserMessageOutput)

        return message