import re
import time
from typing import Any, Awaitable, Callable, Dict, List, Optional, Tuple

from aiogram import BaseMiddleware
from aiogram.filters import BaseFilter
from aiogram.types import CallbackQuery, Message, TelegramObject

from config import Config
from database.db import db


class OwOCommand(BaseFilter):
    """
    Bộ lọc lệnh kép cho Telegram:
    Hỗ trợ cả:
      - Lệnh gạch chéo: /hunt, /h, /hunt@BotName
      - Lệnh tự nhiên không gạch chéo: owo hunt, owo h, owoh, w h
    Trả về `cmd_args: str` để handler sử dụng trực tiếp.
    """

    def __init__(self, command: str, aliases: Optional[List[str]] = None):
        self.commands = [command.lower()] + [a.lower() for a in (aliases or [])]
        joined = "|".join(re.escape(c) for c in sorted(self.commands, key=len, reverse=True))
        # Khớp: /cmd[@bot] [args] HOẶC (owo|w) [space] cmd [args]
        self.pattern = re.compile(
            rf"^(?:/({joined})(?:@\w+)?|(?:owo|w)\s*({joined}))(?:\s+(.*))?$",
            re.IGNORECASE | re.DOTALL,
        )

    async def __call__(self, message: Message) -> bool | Dict[str, Any]:
        if not message.text:
            return False
        text = message.text.strip()
        match = self.pattern.match(text)
        if not match:
            return False
        args = (match.group(3) or "").strip()
        return {"cmd_args": args}


class CooldownManager:
    """Quản lý cooldown trong bộ nhớ RAM (O(1)) kết hợp giảm hồi chiêu từ Guild Buff."""

    def __init__(self):
        # key: (user_id, action) -> expire_timestamp
        self._buckets: Dict[Tuple[int, str], float] = {}

    async def check_and_set(
        self,
        user_id: int,
        action: str,
        chat_id: Optional[int] = None,
    ) -> float:
        """
        Trả về số giây còn lại nếu đang cooldown (> 0).
        Trả về 0.0 nếu được phép thực hiện và đã đặt cooldown mới.
        """
        now = time.monotonic()
        key = (user_id, action)
        expires_at = self._buckets.get(key, 0.0)

        if expires_at > now:
            return round(expires_at - now, 1)

        base_cd = float(Config.COOLDOWNS.get(action, Config.COOLDOWNS["default"]))

        # Nếu là lệnh hunt trong nhóm, kiểm tra buff giảm cooldown của Bang hội
        if action == "hunt" and chat_id and chat_id < 0:
            row = await db.fetchone(
                "SELECT buff_cd_level FROM guilds WHERE chat_id = ?", (chat_id,)
            )
            if row and row["buff_cd_level"] > 0:
                reduction = min(5.0, row["buff_cd_level"] * 0.5)
                base_cd = max(5.0, base_cd - reduction)

        self._buckets[key] = now + base_cd
        return 0.0


cooldown_manager = CooldownManager()


class ThrottlingMiddleware(BaseMiddleware):
    """Chống spam tin nhắn/nút bấm toàn cục (1s/request cơ bản)."""

    def __init__(self, rate_limit: float = 0.8):
        self.rate_limit = rate_limit
        self._last_seen: Dict[int, float] = {}

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        user = data.get("event_from_user")
        if user:
            now = time.monotonic()
            last = self._last_seen.get(user.id, 0.0)
            if now - last < self.rate_limit:
                if isinstance(event, CallbackQuery):
                    await event.answer("⏳ Thao tác quá nhanh, vui lòng đợi chút!", show_alert=False)
                return None
            self._last_seen[user.id] = now

        return await handler(event, data)


async def verify_callback_owner(callback: CallbackQuery, owner_id: int) -> bool:
    """
    Kiểm tra quyền sở hữu nút bấm Inline Keyboard (Anti-Exploit Rule #2).
    """
    if callback.from_user.id != owner_id:
        await callback.answer(
            "🚫 Đây không phải bảng điều khiển của bạn!",
            show_alert=True,
        )
        return False
    return True
