import time
from aiogram import Router
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message

from config import Config
from database.db import db
from middlewares.throttling import OwOCommand

router = Router(name="common")


async def ensure_user(user_id: int, username: str = "", full_name: str = "Adventurer") -> None:
    """Đảm bảo user đã tồn tại trong bảng users & huntbot_stats."""
    async with db.transaction() as conn:
        await conn.execute(
            """
            INSERT INTO users (user_id, username, full_name, cash)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                username = excluded.username,
                full_name = excluded.full_name
            """,
            (user_id, username or "", full_name or "Adventurer", Config.STARTING_CASH),
        )
        await conn.execute(
            "INSERT OR IGNORE INTO huntbot_stats (user_id) VALUES (?)",
            (user_id,),
        )


@router.message(OwOCommand("start", aliases=["help", "menu"]))
async def cmd_start(message: Message) -> None:
    user = message.from_user
    await ensure_user(user.id, user.username or "", user.full_name)

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🏹 Săn thú (/hunt)", callback_data=f"hunt:go:{user.id}"),
                InlineKeyboardButton(text="🐾 Sở thú (/zoo)", callback_data=f"zoo:page:1:{user.id}"),
            ],
            [
                InlineKeyboardButton(text="🎁 Điểm danh (/daily)", callback_data=f"eco:daily:{user.id}"),
                InlineKeyboardButton(text="💰 Ví tiền (/cash)", callback_data=f"eco:cash:{user.id}"),
            ],
        ]
    )

    text = (
        f"✨ <b>Chào mừng {user.full_name} đến với OwO RPG Telegram!</b>\n\n"
        f"Bạn có thể gọi lệnh bằng <code>/lệnh</code> hoặc gõ tự nhiên kiểu Discord "
        f"(ví dụ: <code>owo h</code>, <code>owo cash</code>, <code>owo cf 100</code>).\n\n"
        f"<b>Các phân hệ chính:</b>\n"
        f"• <b>Săn thú:</b> <code>/hunt</code>, <code>/zoo</code>, <code>/sell</code>, <code>/evolve</code>, <code>/fusion</code>\n"
        f"• <b>Kinh tế:</b> <code>/cash</code>, <code>/daily</code>, <code>/shop</code>, <code>/quest</code>\n"
        f"• <b>Đấu thú:</b> <code>/team</code>, <code>/battle</code>, <code>/weapon</code>\n"
        f"• <b>Mini-game:</b> <code>/cf</code>, <code>/slots</code>, <code>/bj</code>, <code>/mines</code>\n"
        f"• <b>Telegram Exclusive:</b> <code>/boss</code>, <code>/market</code>, <code>/guild</code>"
    )
    await message.answer(text, reply_markup=kb)


@router.message(OwOCommand("ping"))
async def cmd_ping(message: Message) -> None:
    t0 = time.perf_counter()
    sent = await message.answer("🏓 Pinging...")
    ms = int((time.perf_counter() - t0) * 1000)
    await sent.edit_text(f"🏓 <b>Pong!</b> Độ trễ API: <code>{ms}ms</code>")
