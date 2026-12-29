from core.dto.rag_models import KnowledgeChunkDTO
from shared.interfaces.ia_embedding_manager import IAIEmbeddingManager
from shared.interfaces.repositories.knowledge_repository import IKnowledgeRepository


class SearchKnowledgeUseCase:
    def __init__(
        self,
        embedding_ai: IAIEmbeddingManager,
        knowledge_repository: IKnowledgeRepository,
    ):
        self.embedding_ai = embedding_ai
        self.knowledge_repository = knowledge_repository

    async def execute(self, query: str, session) -> list[KnowledgeChunkDTO]:
        query_embedding = await self.embedding_ai.embedded_query(text=query)
        return await self.knowledge_repository.search_similar(
            session=session,
            query_embedding=query_embedding,
            limit=3,
        )