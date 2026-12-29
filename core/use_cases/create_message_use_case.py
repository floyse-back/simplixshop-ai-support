from typing import Type

from pydantic import BaseModel

from core.dto.models import UsersContextDTO
from shared.interfaces.ia_manager import IAIManager


class CreateMessageUseCase:
    def __init__(self, ai_manager: IAIManager):
        self.ai_manager = ai_manager

    async def execute(
        self,
        prompt: str,
        system_prompt: str,
        output_model: Type[BaseModel],
        context: UsersContextDTO,
    ) -> BaseModel:
        return await self.ai_manager.create_message(
            prompt=prompt,
            system_prompt=system_prompt,
            output_model=output_model,
            context=context,
        )