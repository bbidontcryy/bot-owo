import asyncio
import logging
from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.exceptions import TelegramRetryAfter

from config import Config
from database.db import db
from database.models import init_db
from handlers import common_handlers
from middlewares.throttling import ThrottlingMiddleware

logging.basicConfig(
    level=getattr(logging, Config.LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


async def start_health_server() -> web.AppRunner:
    """HTTP Server nhẹ chạy song song cho Render / Koyeb / UptimeRobot."""
    app = web.Application()

    async def health(_request: web.Request) -> web.Response:
        return web.json_response({"status": "ok", "service": "owo-telegram-bot"})

    app.router.add_get("/", health)
    app.router.add_get("/health", health)

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, host="0.0.0.0", port=Config.PORT)
    await site.start()
    logger.info("Health-check server listening on port %s", Config.PORT)
    return runner


async def main() -> None:
    if not Config.BOT_TOKEN:
        raise ValueError("Thiếu BOT_TOKEN trong file .env!")

    # 1. Khởi tạo Database (WAL mode)
    await init_db()

    # 2. Khởi tạo HTTP Health Server
    health_runner = await start_health_server()

    # 3. Khởi tạo Bot & Dispatcher
    bot = Bot(
        token=Config.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher()

    # Đăng ký Middleware chống spam toàn cục
    dp.message.middleware(ThrottlingMiddleware(rate_limit=0.8))
    dp.callback_query.middleware(ThrottlingMiddleware(rate_limit=0.6))

    # Đăng ký Routers (các router giai đoạn 2-5 sẽ được gắn thêm tại đây)
    dp.include_router(common_handlers.router)

    logger.info("OwO Telegram Bot is starting polling...")
    try:
        while True:
            try:
                await bot.delete_webhook(drop_pending_updates=True)
                await dp.start_polling(bot)
                break
            except TelegramRetryAfter as e:
                logger.warning("Telegram rate limit hit. Sleeping %ss...", e.retry_after)
                await asyncio.sleep(e.retry_after + 1)
    finally:
        await health_runner.cleanup()
        await db.close()
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
