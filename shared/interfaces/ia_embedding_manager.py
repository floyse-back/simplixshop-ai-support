from abc import ABC, abstractmethod
from typing import List


class IAIEmbeddingManager(ABC):
    @abstractmethod
    async def embedded_texts(self,texts:List[str]) -> List[List[float]]:
        pass

    @abstractmethod
    async def embedded_query(self,text:str) -> List[float]:
        pass