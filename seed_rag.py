import asyncio
import re
from docx import Document

from infrastructure.database.database import get_async_db
from infrastructure.logger.config import configure_logging
from infrastructure.logger.logger import get_logger
from shared.depends.infrastructure.ai_manager import get_embedding_manager
from shared.depends.infrastructure.repositories import get_knowledge_repository

logger = get_logger(__name__)
HEADER_PATTERN = re.compile(r"^\[([a-z]+_\d+)\]\s+(.+)$")


def parse_knowledge_docx(file_path: str) -> list[dict[str, str]]:
    doc = Document(file_path)
    chunks: list[dict[str, str]] = []
    current: dict[str, str] | None = None

    for paragraph in doc.paragraphs:
        text = paragraph.text.strip()
        if not text:
            continue

        match = HEADER_PATTERN.match(text)
        if match:
            if current:
                chunks.append(current)
            current = {
                "source_key": match.group(1),  # наприклад, "service_01"
                "title": match.group(2),       # наприклад, "Чоловіча стрижка"
                "content": "",
            }
            continue

        # Пропускаємо заголовки розділів типу "2. Послуги барбершопу"
        if current and not re.match(r"^\d+\.\s+", text):
            if current["content"]:
                current["content"] += "\n"
            current["content"] += text

    if current:
        chunks.append(current)

    return chunks

async def main_loop():
    configure_logging()
    chunks = parse_knowledge_docx("SimplixShop_Knowledge_Base.docx")
    logger.info(f"Creating embeddings for {len(chunks)} knowledge chunks")

    embedding_manager = get_embedding_manager()
    knowledge_repo = get_knowledge_repository()

    texts_to_embed = [f"{c['title']}\n{c['content']}" for c in chunks]
    embeddings = await embedding_manager.embedded_texts(texts_to_embed)

    async for session in get_async_db():
        for chunk, vector in zip(chunks, embeddings):
            await knowledge_repo.upsert_chunk(
                session=session,
                source_key=chunk["source_key"],
                title=chunk["title"],
                content=chunk["content"],
                embedding=vector,
            )
        await session.commit()
    logger.info(f"Stored {len(chunks)} knowledge chunks")

asyncio.run(main_loop())
