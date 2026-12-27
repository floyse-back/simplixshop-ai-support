from aiogram import Router
from aiogram import F
from aiogram.types import Message

from shared.depends.core.services import get_users_service

router = Router(name="UsersHandler")

users_service = get_users_service()

@router.message(F.text)
async def message_handler(message:Message):
    result = await users_service.create_answer(user_id = message.from_user.id,chat_id = message.chat.id, question = message.text)

    if result is not None:
        await message.reply_to_message.answer(text = result)