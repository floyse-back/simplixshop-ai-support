import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.filters.exception import ExceptionTypeFilter
from aiogram.types import ErrorEvent

from infrastructure.logger.config import configure_logging
from infrastructure.logger.logger import get_logger
from infrastructure.database.database import get_async_db
from infrastructure.redis_client import create_redis_client, verify_redis_connection
from presentation.middleware.register_routers import register_routers
from shared.app_errors import ApplicationError
from shared.config.config import BOT_TOKEN, get_manager_telegram_id
from shared.depends.core.use_cases import get_bot_use_cases
from shared.depends.infrastructure.repositories import get_redis_repository


async def log_application_error(event: ErrorEvent) -> bool:
    logging.getLogger(__name__).error(
        "Application error while processing update %s",
        event.update.update_id,
        exc_info=(
            type(event.exception),
            event.exception,
            event.exception.__traceback__,
        ),
    )
    return True


async def main():
    configure_logging()
    try:
        get_manager_telegram_id()
    except ApplicationError as error:
        logging.getLogger(__name__).error(
            "Invalid bot configuration",
            exc_info=(type(error), error, error.__traceback__),
        )
        raise
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
    redis = create_redis_client()

    dp.errors.register(
        log_application_error,
        ExceptionTypeFilter(ApplicationError),
    )

    try:
        await verify_redis_connection(redis)
        redis_repository = get_redis_repository(redis)
        use_cases = get_bot_use_cases(redis_repository)
        register_routers(
            dp=dp,
            create_user_use_case=use_cases.create_user,
            create_answer_use_case=use_cases.create_answer,
            get_user_conversation_use_case=use_cases.get_user_conversation,
            record_handoff_message_use_case=use_cases.record_handoff_message,
            buffer_user_messages_use_case=use_cases.buffer_user_messages,
            is_manager_handoff_active_use_case=use_cases.is_manager_handoff_active,
            map_manager_message_use_case=use_cases.map_manager_message,
            get_manager_message_user_use_case=use_cases.get_manager_message_user,
            stop_manager_handoff_use_case=use_cases.stop_manager_handoff,
            manager_telegram_id=get_manager_telegram_id(),
            session_provider=get_async_db,
            logger=get_logger(__name__),
        )
        await dp.start_polling(bot)
    except ApplicationError as error:
        logging.getLogger(__name__).error(
            "Application startup failed",
            exc_info=(type(error), error, error.__traceback__),
        )
        raise
    finally:
        await redis.aclose()
        await bot.session.close()



if __name__ == '__main__':
    asyncio.run(main())