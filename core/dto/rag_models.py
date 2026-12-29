from pydantic import BaseModel


class KnowledgeChunkDTO(BaseModel):
    title: str
    content: str