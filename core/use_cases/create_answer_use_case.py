from datetime import datetime

from core.dto.models import UserMessageOutput, UsersContextDTO
from core.exceptions import InvalidAIResponseError, InvalidUserContextError
from core.use_cases.get_users_use_case import GetUsersUseCase
from core.use_cases.search_knowledge_use_case import SearchKnowledgeUseCase
from core.use_cases.update_context_user_use_case import UpdateContextUserUseCase
from shared.config.prompts import system_prompt
from shared.interfaces.ia_embedding_manager import IAIEmbeddingManager
from shared.interfaces.ia_manager import IAIManager
from shared.interfaces.logger import ILogger
from shared.interfaces.repositories.knowledge_repository import IKnowledgeRepository
from shared.interfaces.repositories.users_repository import IUsersRepository


class CreateAnswerUseCase:
    def __init__(
        self,
        users_repository: IUsersRepository,
        ai_manager: IAIManager,
        embedding_manager: IAIEmbeddingManager,
        knowledge_repository: IKnowledgeRepository,
        logger: ILogger,
        max_chat_history: int = 10,
    ):
        self._logger = logger
        self._get_user = GetUsersUseCase(users_repository)
        self._update_context = UpdateContextUserUseCase(users_repository)
        self._ai_manager = ai_manager
        self._search_knowledge = SearchKnowledgeUseCase(
            embedding_ai=embedding_manager,
            knowledge_repository=knowledge_repository,
        )
        self._max_chat_history = max_chat_history

    async def execute(
        self,
        session,
        user_id: int,
        question: str,
    ) -> UserMessageOutput:
        user = await self._get_user.execute(session=session, user_id=user_id)
        context = user.context
        if not isinstance(context, UsersContextDTO):
            raise InvalidUserContextError("User record has no persisted context")

        try:
            knowledge_chunks = await self._search_knowledge.execute(
                query=question,
                session=session,
            )
        except Exception:
            self._logger.exception("Failed to retrieve knowledge for a support request")
            raise

        prompt_parts = [system_prompt]
        if context.summary:
            prompt_parts.append(f"Conversation summary:\n{context.summary}")
        if knowledge_chunks:
            excerpts = "\n\n".join(
                f"{chunk.title}\n{chunk.content}" for chunk in knowledge_chunks
            )
            prompt_parts.append(f"Relevant knowledge excerpts:\n{excerpts}")

        try:
            response = await self._ai_manager.create_message(
                prompt=question,
                system_prompt="\n\n".join(prompt_parts),
                output_model=UserMessageOutput,
                context=context,
            )
        except Exception:
            self._logger.exception("Failed to generate a support answer")
            raise

        if not isinstance(response, UserMessageOutput):
            raise InvalidAIResponseError("AI manager returned an invalid support answer")

        history = context.chat_history
        if history is None:
            history = []
        elif not isinstance(history, list):
            raise InvalidUserContextError("User chat history must be a list or null")

        history.extend(
            [
                {
                    "role": "user",
                    "time": datetime.now().strftime("%Y-%m-%d %H:%M (%A)"),
                    "message": question,
                },
                {
                    "role": "AI",
                    "time": datetime.now().strftime("%Y-%m-%d %H:%M (%A)"),
                    "message": (
                        "[Conversation transferred to a human support manager.]"
                        if response.transfer_to_manager
                        else "\n".join(response.messages)
                    ),
                },
            ]
        )
        context.chat_history = history[-self._max_chat_history :]
        context.summary = response.summary

        try:
            await self._update_context.execute(session=session, context=context)
        except Exception:
            self._logger.exception("Failed to persist user chat context")
            raise

        return response
