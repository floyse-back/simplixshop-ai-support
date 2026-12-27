from core.use_cases.create_answer_use_case import CreateAnswerUseCase
from core.use_cases.create_user_use_case import CreateUserUseCase


class UsersService:
    def __init__(self):
        self.logger = None
        self.create_answer_use_case = CreateAnswerUseCase()
        self.create_user_use_case = CreateUserUseCase()

    async def create_answer(self, user_id: int, chat_id: int, question: str) -> str:
        # Implement the logic to create an answer based on the question
        # You can use AI models or any other logic to generate the answer
        answer = await self.create_answer_use_case.execute(user_id = user_id, chat_id = chat_id, question = question)
        return answer

    async def create_user(self, user_id:int):
        answer = self.upsert_user_use_case.execute(user_id = user_id)
        return answer