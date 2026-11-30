import os
from dataclasses import dataclass
from typing import Dict, Set
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class RarityConfig:
    key: str
    name: str
    emoji: str
    weight: float       # Trọng số tỷ lệ rơi (tổng ~ 100)
    sell_price: int     # Giá bán Cowoncy
    essence: int        # Điểm Essence khi hiến tế
    zoo_points: int     # Điểm sở thú
    stat_mult: float    # Hệ số nhân chỉ số RPG


class Config:
    # --- Core Telegram & Server ---
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")
    ADMIN_IDS: Set[int] = {
        int(x.strip()) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip().isdigit()
    }
    DB_PATH: str = os.getenv("DB_PATH", "owo_game.db")
    PORT: int = int(os.getenv("PORT", "8080"))
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    # --- Kinh tế & Chống lạm phát ---
    CURRENCY_NAME: str = "Cowoncy"
    CURRENCY_EMOJI: str = "🪙"
    STARTING_CASH: int = 500
    HUNT_COST: int = 5
    DAILY_BASE_REWARD: int = 250
    DAILY_STREAK_BONUS: int = 50       # +50 mỗi ngày liên tiếp
    DAILY_MAX_STREAK_BONUS: int = 1500
    MARKET_TAX_RATE: float = 0.05      # Phí sàn P2P 5%
    MAX_GAMBLE_BET: int = 250_000

    # --- Giới hạn hàng ngày ---
    MAX_DAILY_LOOTBOXES: int = 3
    MAX_DAILY_CRATES: int = 3
    LOOTBOX_DROP_CHANCE: float = 0.15  # 15% mỗi lần hunt
    CRATE_DROP_CHANCE: float = 0.12    # 12% mỗi lần hunt

    # --- Cooldown mặc định (giây) ---
    COOLDOWNS: Dict[str, int] = {
        "hunt": 15,
        "battle": 15,
        "gamble": 5,
        "pray": 300,
        "boss_attack": 30,
        "default": 2,
    }

    # --- Tiến hóa & Dung hợp ---
    EVOLVE_STAGE_1_LEVEL: int = 10
    EVOLVE_STAGE_1_ESSENCE: int = 250
    EVOLVE_STAGE_2_LEVEL: int = 25
    EVOLVE_STAGE_2_ESSENCE: int = 1000
    EVOLVE_STAT_BONUS: float = 0.20    # +20% mỗi cấp tiến hóa
    FUSION_REQUIRED_COUNT: int = 3     # Ghép 3 thú cùng bậc

    # --- World Boss & Bang hội ---
    BOSS_SPAWN_HUNT_THRESHOLD: int = 100  # Sau 100 lượt hunt trong nhóm -> Boss xuất hiện
    BOSS_DURATION_MINUTES: int = 60
    GUILD_BUFF_MAX_LEVEL: int = 10

    # --- Bảng phẩm chất (Rarity Tiers) ---
    RARITIES: Dict[str, RarityConfig] = {
        "common":   RarityConfig("common",   "Common",   "⚪", 55.0,   10,    1,     1,    1.00),
        "uncommon": RarityConfig("uncommon", "Uncommon", "🟢", 27.0,   25,    5,     5,    1.15),
        "rare":     RarityConfig("rare",     "Rare",     "🔵", 12.0,   75,    20,    20,   1.35),
        "epic":     RarityConfig("epic",     "Epic",     "🟣", 4.5,    250,   75,    75,   1.60),
        "mythical": RarityConfig("mythical", "Mythical", "🟠", 1.2,    1500,  300,   300,  2.00),
        "fabled":   RarityConfig("fabled",   "Fabled",   "🔴", 0.25,   8000,  1500,  1500, 2.50),
        "special":  RarityConfig("special",  "Special",  "✨", 0.05,   25000, 5000,  5000, 3.00),
    }

    RARITY_ORDER = ["common", "uncommon", "rare", "epic", "mythical", "fabled", "special"]
