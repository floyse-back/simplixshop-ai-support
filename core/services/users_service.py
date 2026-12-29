from core.orchestrators.create_answer_orchestrators import CreateAnswerOrchestrators
from core.use_cases.create_user_use_case import CreateUserUseCase
from shared.interfaces.ia_manager import IAIManager
from shared.interfaces.ia_embedding_manager import IAIEmbeddingManager
from shared.interfaces.logger import ILogger
from shared.interfaces.repositories.knowledge_repository import IKnowledgeRepository
from shared.interfaces.repositories.users_repository import IUsersRepository


class UsersService:
    def __init__(
        self,
        users_repository: IUsersRepository,
        ai_manager: IAIManager,
        embedding_manager: IAIEmbeddingManager,
        knowledge_repository: IKnowledgeRepository,
        logger: ILogger,
    ):
        self.create_answer_orchestrator = CreateAnswerOrchestrators(
            users_repository=users_repository,
            ai_manager=ai_manager,
            embedding_manager=embedding_manager,
            knowledge_repository=knowledge_repository,
            logger=logger,
        )
        self.create_user_use_case = CreateUserUseCase(
            users_repository=users_repository,
            logger=logger,
        )

    async def create_answer(self, session,user_id: int, question: str) -> str:
        answer = await self.create_answer_orchestrator.execute(
            user_id=user_id,
            message=question,
            session=session,
        )
        return answer.message

    async def create_user(self, session,user_id:int):
        return await self.create_user_use_case.execute(
            user_id=user_id,
            session=session,
        )