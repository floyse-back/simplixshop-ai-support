from typing import Union, List
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from shared.config.config import GEMINI_API_KEY
from shared.interfaces.ia_embedding_manager import IAIEmbeddingManager


class EmbeddingGeminiManager(IAIEmbeddingManager):
    def __init__(self,model:str):
        self.model = model
        self.embedding_llm = GoogleGenerativeAIEmbeddings(
            model=model,
            google_api_key=GEMINI_API_KEY,
        )

    async def embedded_texts(self,texts:List[str]) -> List[List[float]]:
        return await self.embedding_llm.aembed_documents(texts,output_dimensionality=768)

    async def embedded_query(self,text:str) -> List[float]:
        return await self.embedding_llm.aembed_query(
            text,
            output_dimensionality=768,
        )