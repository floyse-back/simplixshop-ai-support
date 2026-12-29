from aiogram import Router
from aiogram import F
from aiogram.types import Message

from infrastructure.database.database import get_async_db
from shared.depends.core.services import get_users_service

router = Router(name="UsersHandler")

users_service = get_users_service()

@router.message(F.text)
async def message_handler(message:Message):
    async for session in get_async_db():
        result = await users_service.create_answer(user_id = message.from_user.id, question = message.text,session=session)
    if result is not None:
        await message.answer(text = result)