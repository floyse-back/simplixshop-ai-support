from pgvector.sqlalchemy import Vector
from sqlalchemy import Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from infrastructure.database.database import Base


class KnowledgeChunk(Base):
    __tablename__ = 'knowledge_chunks'

    id:Mapped[int] = mapped_column(Integer,primary_key=True)
    source_key:Mapped[str] = mapped_column(String(128),unique=True,index=True)
    title: Mapped[str] = mapped_column(String(255))
    content: Mapped[str] = mapped_column(Text)

    embedding: Mapped[list[float]] = mapped_column(Vector(768))