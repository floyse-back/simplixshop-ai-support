from aiogram import F, Router
from aiogram.types import ForceReply, Message

from core.use_cases.create_answer_use_case import CreateAnswerUseCase
from core.use_cases.create_user_use_case import CreateUserUseCase
from core.use_cases.get_user_conversation_use_case import (
    GetUserConversationUseCase,
)
from core.use_cases.is_manager_handoff_active_use_case import (
    IsManagerHandoffActiveUseCase,
)
from core.use_cases.map_manager_message_use_case import MapManagerMessageUseCase
from core.use_cases.record_handoff_message_use_case import (
    RecordHandoffMessageUseCase,
)
from presentation.services.telegram_messages import split_telegram_text
from presentation.exceptions import ManagerHandoffError
from shared.config.config import get_manager_telegram_id

router = Router(name="UsersHandler")


def is_customer_message(message: Message) -> bool:
    manager_id = get_manager_telegram_id()
    if message.text is None or message.text.startswith("/"):
        return False
    return (
        message.from_user is not None
        and (
            message.from_user.id != manager_id
            or message.reply_to_message is None
        )
    )


@router.message(F.text, is_customer_message)
async def message_handler(
    message: Message,
    create_user_use_case: CreateUserUseCase,
    create_answer_use_case: CreateAnswerUseCase,
    get_user_conversation_use_case: GetUserConversationUseCase,
    record_handoff_message_use_case: RecordHandoffMessageUseCase,
    is_manager_handoff_active_use_case: IsManagerHandoffActiveUseCase,
    map_manager_message_use_case: MapManagerMessageUseCase,
    session,
    combined_user_message: str | None = None,
):
    if message.from_user is None or message.text is None:
        return

    user_id = message.from_user.id
    await create_user_use_case.execute(
        session=session,
        user_id=user_id,
        username=message.from_user.username,
    )
    if await is_manager_handoff_active_use_case.execute(user_id):
        manager_id = get_manager_telegram_id()
        if manager_id is None:
            raise ManagerHandoffError("MANAGER_TELEGRAM_ID is required for handoff")
        username = message.from_user.username
        username_label = f"@{username}" if username else "(username відсутній)"
        await record_handoff_message_use_case.execute(
            session=session,
            user_id=user_id,
            message=message.text,
            from_manager=False,
        )
        try:
            chunks = split_telegram_text(
                f"Повідомлення від користувача {username_label} "
                f"(ID: {user_id}):\n\n{message.text}"
            )
            forwarded_messages = [
                await message.bot.send_message(
                    chat_id=manager_id,
                    text=chunk,
                    reply_markup=(
                        ForceReply(
                            selective=True,
                            input_field_placeholder="Відповідь клієнту",
                        )
                        if index == len(chunks) - 1
                        else None
                    ),
                )
                for index, chunk in enumerate(chunks)
            ]
        except Exception as error:
            raise ManagerHandoffError("Failed to forward customer message") from error
        for forwarded_message in forwarded_messages:
            await map_manager_message_use_case.execute(
                forwarded_message.message_id,
                user_id,
            )
        return

    if combined_user_message is None:
        raise ManagerHandoffError("Buffered customer message was not provided")

    result = await create_answer_use_case.execute(
        user_id=user_id,
        question=combined_user_message,
        session=session,
    )

    if result.transfer_to_manager:
        manager_id = get_manager_telegram_id()
        if manager_id is None:
            raise ManagerHandoffError("MANAGER_TELEGRAM_ID is required for handoff")
        context = await get_user_conversation_use_case.execute(
            session=session,
            user_id=user_id,
        )
        history = context.chat_history if isinstance(context.chat_history, list) else []
        history_text = "\n".join(
            f"{'Клієнт' if entry.get('role') == 'user' else 'Підтримка'}: "
            f"{entry.get('message', '')}"
            for entry in history
            if isinstance(entry, dict) and isinstance(entry.get("message"), str)
        )
        username = message.from_user.username
        username_label = f"@{username}" if username else "(username відсутній)"
        handoff_text = (
            f"Потрібна відповідь менеджера.\n"
            f"Користувач: {username_label} (ID: {user_id})\n\n"
            f"Контекст від AI:\n{context.summary or result.summary}\n\n"
            f"Історія чату:\n{history_text or '(історія порожня)'}\n\n"
            "Натисніть Reply на цьому повідомленні та напишіть відповідь клієнту. "
            "Щоб повернути чат до AI, надішліть /stop reply на це повідомлення."
        )
        try:
            chunks = split_telegram_text(handoff_text)
            manager_messages = [
                await message.bot.send_message(
                    chat_id=manager_id,
                    text=chunk,
                    reply_markup=(
                        ForceReply(
                            selective=True,
                            input_field_placeholder="Відповідь клієнту",
                        )
                        if index == len(chunks) - 1
                        else None
                    ),
                )
                for index, chunk in enumerate(chunks)
            ]
        except Exception as error:
            raise ManagerHandoffError("Failed to send manager escalation") from error
        for index, manager_message in enumerate(manager_messages):
            await map_manager_message_use_case.execute(
                manager_message.message_id,
                user_id,
                activate_handoff=index == 0,
            )
        try:
            await message.answer(
                "Ваше звернення передано менеджеру. Він відповість тут у чаті."
            )
        except Exception as error:
            raise ManagerHandoffError("Failed to confirm manager handoff") from error
        return

    for segment in result.messages:
        for chunk in split_telegram_text(segment):
            await message.answer(text=chunk)