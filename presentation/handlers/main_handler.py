from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from infrastructure.database.database import get_async_db
from shared.depends.core.services import get_users_service

router = Router(name="main_handler")

users_service = get_users_service()

@router.message(CommandStart())
async def start_handler(message: Message):
    await message.answer("Hello! I'm your AI support bot. How can I assist you today?")
    async for session in get_async_db():
        await users_service.create_user(user_id = message.from_user.id,session=session)