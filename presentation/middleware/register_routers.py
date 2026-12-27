from aiogram import Dispatcher
from presentation.handlers.main_handler import router as main_router

def register_routers(dp:Dispatcher):
    """
    Class to register routers
    :param dp:
    :return:
    """
    dp.include_routers(main_router)