from typing import Union, List

from langchain_core.messages import SystemMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel

from infrastructure.database.models.users_models import UsersContext
from shared.config.config import GEMINI_API_KEY
from shared.interfaces.ia_manager import IAIManager


class GeminiManager(IAIManager):
    def __init__(self,models:Union[str,List[str]] = "gemini-2.5-flash"):
        self.models = models
        self.llm = self.get_llms(models=models)
        if len(self.llm) >= 2:
            self.llm_primary = self.llm[0].with_fallbacks(self.llm[1:])
        else:
            self.llm_primary = self.llm[0]

    @staticmethod
    def get_llms(models:Union[str, List[str]]) -> List[ChatGoogleGenerativeAI]:
        if isinstance(models, str):
            models = [models]

        return [
            ChatGoogleGenerativeAI(
                model = model,
                google_api_key = GEMINI_API_KEY
            ) for model in models
        ]

    async def create_message(self,prompt:str,output_model:BaseModel,context:UsersContext):
        structured_llm = self.llm_primary.with_structured_output(output_model)
        print("Тут починаємо!!!")
        response = await structured_llm.ainvoke([
            SystemMessage(content="Відповідай користувачу будь ласка!!!"),
            HumanMessage(content=prompt)]
        )
        print(f"Відповідь від АІ {response}")
        return response