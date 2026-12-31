from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from core.use_cases.create_user_use_case import CreateUserUseCase

router = Router(name="main_handler")


@router.message(CommandStart())
async def start_handler(
    message: Message,
    create_user_use_case: CreateUserUseCase,
    session,
):
    await message.answer("Hello! I'm your AI support bot. How can I assist you today?")
    await create_user_use_case.execute(
        user_id=message.from_user.id,
        username=message.from_user.username,
        session=session,
    )