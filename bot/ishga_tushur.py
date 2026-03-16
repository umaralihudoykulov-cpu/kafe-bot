import asyncio
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from bot.sozlamalar import BOT_TOKEN

# Routers
from bot.routers import start_router, user_menu_router, order_router, admin_menu_router, admin_kategoriya_router

async def main() -> None:
    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN .env ichida yo‘q!")

    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())

    # include routers
    # dp.include_router(start_router.router)
    # dp.include_router(user_menu_router.router)
    # dp.include_router(order_router.router)
    # dp.include_router(admin_menu_router.router)
    # dp.include_router(admin_kategoriya_router.router)
    dp.include_router(start_router)
    dp.include_router(user_menu_router)
    dp.include_router(order_router)
    dp.include_router(admin_menu_router)
    dp.include_router(admin_kategoriya_router)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())