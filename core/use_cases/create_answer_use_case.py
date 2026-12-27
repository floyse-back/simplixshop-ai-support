from typing import Optional


class CreateAnswerUseCase():
    def __init__(self):
        self.logger = None

    async def execute(self, user_id:int, chat_id:int, question:str) -> Optional[str]:


        return f"This is a response to your question: {question}"