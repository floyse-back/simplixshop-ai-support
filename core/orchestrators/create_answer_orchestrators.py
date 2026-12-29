from datetime import datetime

from core.dto.models import UserMessageOutput, UsersContextDTO
from core.use_cases.create_message_use_case import CreateMessageUseCase
from core.use_cases.get_users_use_case import GetUsersUseCase
from core.use_cases.search_knowledge_use_case import SearchKnowledgeUseCase
from core.use_cases.update_context_user_use_case import UpdateContextUserUseCase
from shared.config.prompts import system_prompt
from shared.interfaces.ia_embedding_manager import IAIEmbeddingManager
from shared.interfaces.ia_manager import IAIManager
from shared.interfaces.logger import ILogger
from shared.interfaces.repositories.knowledge_repository import IKnowledgeRepository
from shared.interfaces.repositories.users_repository import IUsersRepository


class CreateAnswerOrchestrators:
    def __init__(
        self,
        users_repository: IUsersRepository,
        ai_manager: IAIManager,
        embedding_manager: IAIEmbeddingManager,
        knowledge_repository: IKnowledgeRepository,
        logger: ILogger,
    ):
        self.logger = logger
        self.get_users_use_case = GetUsersUseCase(
            users_repository=users_repository
        )
        self.update_context_user_use_case = UpdateContextUserUseCase(
            users_repository=users_repository,
        )
        self.create_message_use_case = CreateMessageUseCase(
            ai_manager=ai_manager
        )
        self.search_knowledge_use_case = SearchKnowledgeUseCase(
            embedding_ai=embedding_manager,
            knowledge_repository=knowledge_repository,
        )
        self.__max_chat_history_limit = 10

    async def execute(self, user_id: int, message: str, session) -> UserMessageOutput:
        now_user = datetime.now().strftime("%Y-%m-%d %H:%M (%A)")
        user = await self.get_users_use_case.execute(
            session=session,
            user_id=user_id,
        )
        user_context = user.context
        if not isinstance(user_context, UsersContextDTO):
            self.logger.error("User record has no persisted context")
            raise ValueError("User record has no persisted context")

        self.logger.info("Creating an embedding for a support request")
        try:
            knowledge_chunks = await self.search_knowledge_use_case.execute(
                query=message,
                session=session,
            )
        except Exception:
            self.logger.exception("Failed to retrieve knowledge for a support request")
            raise

        system_parts = [system_prompt]
        if user_context.summary:
            system_parts.append(f"Conversation summary:\n{user_context.summary}")
        if knowledge_chunks:
            excerpts = "\n\n".join(
                f"{chunk.title}\n{chunk.content}" for chunk in knowledge_chunks
            )
            system_parts.append(f"Relevant knowledge excerpts:\n{excerpts}")

        self.logger.info(
            f"Generating a support answer using {len(knowledge_chunks)} knowledge excerpts"
        )
        try:
            message_answer = await self.create_message_use_case.execute(
                prompt=message,
                system_prompt="\n\n".join(system_parts),
                output_model=UserMessageOutput,
                context=user_context,
            )
        except Exception:
            self.logger.exception("Failed to generate a support answer")
            raise

        if not isinstance(message_answer, UserMessageOutput):
            raise TypeError("AI manager returned an invalid support answer")

        history = user_context.chat_history
        if history is None:
            history = []
        elif not isinstance(history, list):
            raise TypeError("User chat history must be a list or null")

        history.extend(
            [
                {
                    "role": "user",
                    "time": now_user,
                    "message": message,
                },
                {
                    "role": "AI",
                    "time": datetime.now().strftime("%Y-%m-%d %H:%M (%A)"),
                    "message": message_answer.message,
                },
            ]
        )
        user_context.chat_history = history[-self.__max_chat_history_limit :]
        user_context.summary = message_answer.summary

        try:
            await self.update_context_user_use_case.execute(
                session=session,
                context=user_context,
            )
        except Exception:
            self.logger.exception("Failed to persist user chat context")
            raise

        return message_answer
