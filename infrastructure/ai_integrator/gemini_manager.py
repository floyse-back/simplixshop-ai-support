from typing import List, Optional, Union

from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel

from shared.config.config import GEMINI_API_KEY
from infrastructure.exceptions import AIProviderError
from shared.interfaces.ia_manager import IAIManager
from shared.interfaces.models import UsersContextDTO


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

    async def create_message(
        self,
        prompt: str,
        output_model: type[BaseModel],
        system_prompt: str,
        context: UsersContextDTO,
    ) -> BaseModel:
        try:
            structured_llm = self.llm_primary.with_structured_output(output_model)
            chat_history = (
                context.chat_history
                if isinstance(context.chat_history, list)
                else None
            )
            response = await structured_llm.ainvoke(
                [
                    SystemMessage(content=system_prompt),
                    *self.__dto_chat_history(chat_history=chat_history),
                    HumanMessage(content=prompt),
                ]
            )
        except Exception as error:
            raise AIProviderError("Failed to generate a structured AI response") from error
        return response

    def __dto_chat_history(
        self,
        chat_history: Optional[List[dict]],
    ) -> List[Union[AIMessage, HumanMessage]]:
        if chat_history is None:
            return []
        messages: List[Union[AIMessage, HumanMessage]] = []
        for item in chat_history:
            if not isinstance(item, dict):
                continue
            role = item.get("role")
            content = item.get("message")
            if not isinstance(content, str):
                continue
            if role == "AI":
                messages.append(AIMessage(content=content))
            elif role == "user":
                messages.append(HumanMessage(content=content))
        return messages
