from typing import Optional

from pydantic import BaseModel

from core.dto.models import UsersContextDTO
from shared.interfaces.ia_manager import IAIManager


class CreateMessageUseCase:
    def __init__(self,ai_manager:IAIManager):
        self.ai_manager = ai_manager

    async def execute(self,prompt:str,system_prompt:str,output_model:BaseModel) -> Optional[str]:
        response = await self.ai_manager.create_message(
            prompt=prompt,
            output_model=output_model,
            context=UsersContextDTO(system_prompt=system_prompt)
        )

        return response.message