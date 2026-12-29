from abc import ABC, abstractmethod
from typing import List

from core.dto.rag_models import KnowledgeChunkDTO


class IKnowledgeRepository(ABC):
    @abstractmethod
    async def upsert_chunk(
        self, session, source_key: str, title: str, content: str, embedding: List[float]
    ) -> None:
        pass

    @abstractmethod
    async def search_similar(
        self, session, query_embedding: List[float], limit: int
    ) -> List[KnowledgeChunkDTO]:
        pass