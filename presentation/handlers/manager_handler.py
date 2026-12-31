from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import ForceReply, Message

from core.use_cases.get_manager_message_user_use_case import (
    GetManagerMessageUserUseCase,
)
from core.use_cases.record_handoff_message_use_case import (
    RecordHandoffMessageUseCase,
)
from core.use_cases.stop_manager_handoff_use_case import StopManagerHandoffUseCase
from presentation.exceptions import ManagerHandoffError
from presentation.services.telegram_messages import split_telegram_text
from shared.config.config import get_manager_telegram_id
from shared.interfaces.logger import ILogger

router = Router(name="manager_handler")


def is_configured_manager(message: Message) -> bool:
    manager_id = get_manager_telegram_id()
    return (
        manager_id is not None
        and message.from_user is not None
        and message.from_user.id == manager_id
    )


@router.message(Command("stop"), is_configured_manager)
async def stop_manager_handoff(
    message: Message,
    stop_manager_handoff_use_case: StopManagerHandoffUseCase,
) -> None:
    replied_message = message.reply_to_message
    if replied_message is None:
        await message.answer("Відповідайте командою /stop на повідомлення ескалації.")
        return

    user_id = await stop_manager_handoff_use_case.execute(
        replied_message.message_id,
    )
    if user_id is None:
        await message.answer("Активну ескалацію для цього повідомлення не знайдено.")
        return

    await message.answer(f"Чат з користувачем {user_id} знову обробляє AI.")


@router.message(F.text, is_configured_manager)
async def relay_manager_reply(
    message: Message,
    get_manager_message_user_use_case: GetManagerMessageUserUseCase,
    record_handoff_message_use_case: RecordHandoffMessageUseCase,
    logger: ILogger,
    session,
) -> None:
    replied_message = message.reply_to_message
    if replied_message is None or message.text is None:
        return
    if message.text.startswith("/"):
        return

    user_id = await get_manager_message_user_use_case.execute(
        replied_message.message_id,
    )
    if user_id is None:
        logger.warning("Manager reply does not match an active customer message")
        return

    try:
        chunks = split_telegram_text(message.text)
        for index, chunk in enumerate(chunks):
            await message.bot.send_message(
                chat_id=user_id,
                text=chunk,
                reply_markup=(
                    ForceReply(
                        selective=True,
                        input_field_placeholder="Відповідь менеджеру",
                    )
                    if index == len(chunks) - 1
                    else None
                ),
            )
    except Exception as error:
        raise ManagerHandoffError("Failed to deliver manager reply to customer") from error

    await record_handoff_message_use_case.execute(
        session=session,
        user_id=user_id,
        message=message.text,
        from_manager=True,
    )
