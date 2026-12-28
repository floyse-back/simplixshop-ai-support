from aiogram import Dispatcher
from presentation.handlers.main_handler import router as main_router
from presentation.handlers.users_handler import router as users_router


def register_routers(dp:Dispatcher):
    """
    Class to register routers
    :param dp:
    :return:
    """
    dp.include_routers(main_router)
    dp.include_routers(users_router)