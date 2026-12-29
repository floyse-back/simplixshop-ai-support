from aiogram import Bot, Dispatcher

import asyncio

from infrastructure.logger.config import configure_logging
from presentation.middleware.register_routers import register_routers
from shared.config.config import BOT_TOKEN


async def main():
    configure_logging()
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()

    register_routers(dp = dp)

    await dp.start_polling(bot)



if __name__ == '__main__':
    asyncio.run(main())