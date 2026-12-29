from abc import ABC, abstractmethod
from typing import Type

from pydantic import BaseModel

from shared.interfaces.models import UsersContextDTO


class IAIManager(ABC):
    @abstractmethod
    async def create_message(
        self,
        prompt: str,
        output_model: Type[BaseModel],
        system_prompt: str,
        context: UsersContextDTO,
    ) -> BaseModel:
        pass