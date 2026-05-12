import asyncio
from .bot import bot, dp
from .handlers import start, menu, cart, order, registration, favorites
from .config import BOT_TOKEN


async def main():
    dp.include_router(registration.router)
    dp.include_router(start.router)
    dp.include_router(menu.router)
    dp.include_router(cart.router)
    dp.include_router(order.router)
    dp.include_router(favorites.router)

    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    print("Bot is starting...")
    asyncio.run(main())



