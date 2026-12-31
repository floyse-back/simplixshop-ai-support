from typing import List

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from core.dto.rag_models import KnowledgeChunkDTO
from infrastructure.exceptions import DataStoreError
from infrastructure.database.models.knowledge_models import KnowledgeChunk
from shared.interfaces.repositories.knowledge_repository import IKnowledgeRepository


class KnowledgeRepository(IKnowledgeRepository):
    async def upsert_chunk(
        self, session, source_key: str, title: str, content: str, embedding: List[float]
    ) -> None:
        stmt = insert(KnowledgeChunk).values(
            source_key=source_key,
            title=title,
            content=content,
            embedding=embedding
        )

        stmt = stmt.on_conflict_do_update(
            index_elements=[KnowledgeChunk.source_key],
            set_={
                "title": stmt.excluded.title,
                "content": stmt.excluded.content,
                "embedding": stmt.excluded.embedding
            }
        )
        try:
            await session.execute(stmt)
        except Exception as error:
            raise DataStoreError("Failed to store a knowledge chunk") from error

    async def search_similar(
        self, session, query_embedding: List[float], limit: int
    ) -> List[KnowledgeChunkDTO]:
        stmt = (
            select(KnowledgeChunk)
            .order_by(KnowledgeChunk.embedding.cosine_distance(query_embedding))
            .limit(limit)
        )

        try:
            result = await session.execute(stmt)
            return [
                KnowledgeChunkDTO(title=chunk.title, content=chunk.content)
                for chunk in result.scalars().all()
            ]
        except Exception as error:
            raise DataStoreError("Failed to search the knowledge base") from error