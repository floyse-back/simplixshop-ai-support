from core.orchestrators.create_answer_orchestrators import CreateAnswerOrchestrators
from core.use_cases.create_user_use_case import CreateUserUseCase
from shared.interfaces.ia_manager import IAIManager
from shared.interfaces.repositories.users_repository import IUsersRepository


class UsersService:
    def __init__(self,users_repository:IUsersRepository,ai_manager:IAIManager):
        self.logger = None
        self.create_answer_orchestrator = CreateAnswerOrchestrators(
            users_repository = users_repository,
            ai_manager=ai_manager
        )
        self.create_user_use_case = CreateUserUseCase(users_repository = users_repository)

    async def create_answer(self, session,user_id: int, question: str) -> str:
        # Implement the logic to create an answer based on the question
        # You can use AI models or any other logic to generate the answer
        answer = await self.create_answer_orchestrator.execute(user_id = user_id,message=question, session=session)
        return answer

    async def create_user(self, session,user_id:int):
        answer = await self.create_user_use_case.execute(user_id = user_id,session=session)
        return answer