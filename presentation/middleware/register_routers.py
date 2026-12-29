from aiogram import Dispatcher
from infrastructure.logger.logger import get_logger
from presentation.handlers.main_handler import router as main_router
from presentation.handlers.users_handler import router as users_router
from presentation.middleware.rate_limiter import RateLimitMiddleware


def register_routers(dp: Dispatcher) -> None:
    """
    Register message limiting and application routers.
    :param dp:
    :return:
    """
    dp.message.outer_middleware(
        RateLimitMiddleware(logger=get_logger(__name__))
    )
    dp.include_routers(main_router)
    dp.include_routers(users_router)