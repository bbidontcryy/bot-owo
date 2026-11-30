import logging
from database.db import db

logger = logging.getLogger(__name__)

SCHEMA_SQL = """
-- 1. Người chơi & Kinh tế & Hồ sơ xã hội
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    username TEXT DEFAULT '',
    full_name TEXT DEFAULT 'Adventurer',
    cash INTEGER NOT NULL DEFAULT 500 CHECK(cash >= 0),
    essence INTEGER NOT NULL DEFAULT 0 CHECK(essence >= 0),
    weapon_shards INTEGER NOT NULL DEFAULT 0 CHECK(weapon_shards >= 0),
    xp INTEGER NOT NULL DEFAULT 0,
    level INTEGER NOT NULL DEFAULT 1,
    luck INTEGER NOT NULL DEFAULT 0,
    cookies INTEGER NOT NULL DEFAULT 0,
    daily_streak INTEGER NOT NULL DEFAULT 0,
    last_daily_ts INTEGER DEFAULT 0,
    total_hunts INTEGER NOT NULL DEFAULT 0,
    battle_wins INTEGER NOT NULL DEFAULT 0,
    battle_losses INTEGER NOT NULL DEFAULT 0,
    daily_lootboxes INTEGER NOT NULL DEFAULT 0,
    daily_crates INTEGER NOT NULL DEFAULT 0,
    last_reset_date TEXT DEFAULT '',
    partner_id INTEGER DEFAULT NULL,
    married_at INTEGER DEFAULT NULL,
    intimacy INTEGER NOT NULL DEFAULT 0,
    wallpaper TEXT DEFAULT 'default',
    created_at INTEGER NOT NULL DEFAULT (strftime('%s', 'now'))
);

-- 2. Sở thú & Đội hình thú cưng của người chơi
-- Thiết kế chuẩn OwO: mỗi loài là 1 dòng; count là số lượng bản sao dự trữ.
-- Bán/Hiến tế chỉ giảm count (giữ lại thú nếu đang trong team hoặc evolution > 0).
CREATE TABLE IF NOT EXISTS user_animals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    animal_id TEXT NOT NULL,
    count INTEGER NOT NULL DEFAULT 1 CHECK(count >= 0),
    custom_name TEXT DEFAULT NULL,
    level INTEGER NOT NULL DEFAULT 1,
    xp INTEGER NOT NULL DEFAULT 0,
    evolution_stage INTEGER NOT NULL DEFAULT 0, -- 0: thường, 1: Shiny Lv10, 2: Radiant Lv25
    team_slot INTEGER DEFAULT NULL CHECK(team_slot IN (1, 2, 3)),
    weapon_instance_id INTEGER DEFAULT NULL,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    UNIQUE(user_id, animal_id)
);

-- 3. HuntBot (Săn tự động offline)
CREATE TABLE IF NOT EXISTS huntbot_stats (
    user_id INTEGER PRIMARY KEY,
    efficiency INTEGER NOT NULL DEFAULT 1, -- Số thú/giờ
    duration INTEGER NOT NULL DEFAULT 1,   -- Thời gian chạy tối đa (giờ)
    cost INTEGER NOT NULL DEFAULT 1,       -- Giảm chi phí Cowoncy
    gain INTEGER NOT NULL DEFAULT 1,       -- Tăng Essence rơi
    experience INTEGER NOT NULL DEFAULT 1, -- Tăng XP nhận được
    radar INTEGER NOT NULL DEFAULT 1,      -- Tăng tỷ lệ thú hiếm
    running_until INTEGER DEFAULT 0,       -- Unix timestamp kết thúc
    pending_animals INTEGER DEFAULT 0,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- 4. Kho đồ (Lootbox, Crate, Gems, Nhẫn cưới, Vật phẩm tiêu hao)
CREATE TABLE IF NOT EXISTS inventory (
    user_id INTEGER NOT NULL,
    item_id TEXT NOT NULL,
    quantity INTEGER NOT NULL DEFAULT 0 CHECK(quantity >= 0),
    PRIMARY KEY (user_id, item_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- 5. Gems đang kích hoạt (Buff săn thú)
CREATE TABLE IF NOT EXISTS active_gems (
    user_id INTEGER NOT NULL,
    gem_type TEXT NOT NULL, -- 'hunting', 'empowered', 'lucky'
    item_id TEXT NOT NULL,
    uses_left INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (user_id, gem_type),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- 6. Kho Vũ khí cá nhân (Mỗi món vũ khí là 1 thực thể riêng có chỉ số roll ngẫu nhiên)
CREATE TABLE IF NOT EXISTS user_weapons (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    weapon_id TEXT NOT NULL,
    rarity TEXT NOT NULL,
    level INTEGER NOT NULL DEFAULT 1,
    stat_roll REAL NOT NULL DEFAULT 1.0, -- Hệ số phẩm chất từ 0.85 -> 1.25
    is_locked INTEGER NOT NULL DEFAULT 0,
    created_at INTEGER NOT NULL DEFAULT (strftime('%s', 'now')),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- 7. Nhiệm vụ hàng ngày (Quests)
CREATE TABLE IF NOT EXISTS quests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    quest_date TEXT NOT NULL,
    quest_type TEXT NOT NULL, -- 'hunt', 'battle_win', 'gamble', 'cookie', 'pray'
    description TEXT NOT NULL,
    target INTEGER NOT NULL,
    progress INTEGER NOT NULL DEFAULT 0,
    reward_cash INTEGER NOT NULL,
    reward_lootbox INTEGER NOT NULL DEFAULT 0,
    is_claimed INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- 8. Sàn giao dịch P2P (Market)
CREATE TABLE IF NOT EXISTS market_listings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    seller_id INTEGER NOT NULL,
    item_type TEXT NOT NULL CHECK(item_type IN ('animal', 'weapon')),
    item_ref_id TEXT NOT NULL,    -- animal_id hoặc weapon_instance_id
    item_snapshot TEXT NOT NULL,  -- JSON mô tả chi tiết (rarity, level, stat_roll...)
    price INTEGER NOT NULL CHECK(price > 0),
    status TEXT NOT NULL DEFAULT 'active' CHECK(status IN ('active', 'sold', 'cancelled')),
    buyer_id INTEGER DEFAULT NULL,
    created_at INTEGER NOT NULL DEFAULT (strftime('%s', 'now')),
    FOREIGN KEY (seller_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- 9. Bang hội Nhóm (Telegram Group Guilds & Admin Config)
CREATE TABLE IF NOT EXISTS guilds (
    chat_id INTEGER PRIMARY KEY,
    title TEXT DEFAULT 'Unnamed Guild',
    level INTEGER NOT NULL DEFAULT 1,
    treasury INTEGER NOT NULL DEFAULT 0 CHECK(treasury >= 0),
    hunt_counter INTEGER NOT NULL DEFAULT 0,
    buff_sell_level INTEGER NOT NULL DEFAULT 0, -- +2% giá bán mỗi cấp
    buff_cd_level INTEGER NOT NULL DEFAULT 0,   -- -0.5s cooldown hunt mỗi cấp
    total_points INTEGER NOT NULL DEFAULT 0,
    disabled_modules TEXT NOT NULL DEFAULT '[]' -- JSON array các module bị tắt
);

-- 10. Group Raid World Boss
CREATE TABLE IF NOT EXISTS world_bosses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id INTEGER NOT NULL,
    boss_name TEXT NOT NULL,
    boss_emoji TEXT NOT NULL,
    max_hp INTEGER NOT NULL,
    current_hp INTEGER NOT NULL,
    reward_pool INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'active' CHECK(status IN ('active', 'defeated', 'escaped')),
    spawned_at INTEGER NOT NULL DEFAULT (strftime('%s', 'now')),
    expires_at INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS boss_damage (
    boss_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    damage_dealt INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (boss_id, user_id),
    FOREIGN KEY (boss_id) REFERENCES world_bosses(id) ON DELETE CASCADE
);

-- 11. Xổ số hàng ngày (Lottery)
CREATE TABLE IF NOT EXISTS lottery_entries (
    round_date TEXT NOT NULL,
    user_id INTEGER NOT NULL,
    tickets INTEGER NOT NULL DEFAULT 0 CHECK(tickets >= 0),
    PRIMARY KEY (round_date, user_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- 12. Lời cầu hôn đang chờ
CREATE TABLE IF NOT EXISTS marriage_proposals (
    proposer_id INTEGER NOT NULL,
    target_id INTEGER NOT NULL,
    ring_id TEXT NOT NULL,
    created_at INTEGER NOT NULL DEFAULT (strftime('%s', 'now')),
    PRIMARY KEY (proposer_id, target_id)
);

-- Indexes tăng tốc truy vấn bảng xếp hạng & chợ
CREATE INDEX IF NOT EXISTS idx_users_cash ON users(cash DESC);
CREATE INDEX IF NOT EXISTS idx_user_animals_uid ON user_animals(user_id);
CREATE INDEX IF NOT EXISTS idx_market_active ON market_listings(status, item_type);
CREATE INDEX IF NOT EXISTS idx_boss_chat_active ON world_bosses(chat_id, status);
"""


async def init_db() -> None:
    """Khởi tạo kết nối và toàn bộ bảng dữ liệu."""
    await db.connect()
    await db.conn.executescript(SCHEMA_SQL)
    logger.info("All database tables & indexes initialized successfully.")
