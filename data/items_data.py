from dataclasses import dataclass
from typing import Dict, Optional


@dataclass(frozen=True)
class ItemDef:
    id: str
    name: str
    emoji: str
    category: str          # 'box', 'gem', 'ring', 'consumable'
    buy_price: int         # 0 nếu không bán trong shop (chỉ rơi)
    description: str
    gem_type: Optional[str] = None      # 'hunting', 'empowered', 'lucky'
    gem_uses: int = 0
    gem_bonus: float = 0.0


ITEMS_BY_ID: Dict[str, ItemDef] = {
    # --- Rương quà ---
    "lootbox": ItemDef(
        id="lootbox",
        name="Hộp Quà Gem",
        emoji="🎁",
        category="box",
        buy_price=0,
        description="Mở ra nhận ngẫu nhiên các loại Gem hỗ trợ săn thú.",
    ),
    "weapon_crate": ItemDef(
        id="weapon_crate",
        name="Rương Vũ Khí",
        emoji="🧰",
        category="box",
        buy_price=0,
        description="Mở ra nhận ngẫu nhiên 1 Vũ khí chiến đấu.",
    ),

    # --- Gems (Đá cường hóa săn thú) ---
    "gem_hunt_common": ItemDef(
        id="gem_hunt_common",
        name="Ngọc Săn Bắn (Thường)",
        emoji="💎",
        category="gem",
        buy_price=1000,
        description="Bắt thêm +1 thú mỗi lần /hunt (25 lượt).",
        gem_type="hunting",
        gem_uses=25,
        gem_bonus=1.0,
    ),
    "gem_hunt_epic": ItemDef(
        id="gem_hunt_epic",
        name="Ngọc Săn Bắn (Sử Thi)",
        emoji="💠",
        category="gem",
        buy_price=4500,
        description="Bắt thêm +2 thú mỗi lần /hunt (50 lượt).",
        gem_type="hunting",
        gem_uses=50,
        gem_bonus=2.0,
    ),
    "gem_lucky_rare": ItemDef(
        id="gem_lucky_rare",
        name="Ngọc May Mắn (Hiếm)",
        emoji="🍀",
        category="gem",
        buy_price=2500,
        description="Tăng +35% tỷ lệ gặp thú Rare trở lên (30 lượt).",
        gem_type="lucky",
        gem_uses=30,
        gem_bonus=0.35,
    ),
    "gem_xp_rare": ItemDef(
        id="gem_xp_rare",
        name="Ngọc Kinh Nghiệm (Hiếm)",
        emoji="🌟",
        category="gem",
        buy_price=2000,
        description="Nhân đôi (x2) XP thú nhận được khi /hunt (30 lượt).",
        gem_type="empowered",
        gem_uses=30,
        gem_bonus=2.0,
    ),

    # --- Nhẫn cưới (Shop) ---
    "ring_silver": ItemDef(
        id="ring_silver",
        name="Nhẫn Bạc",
        emoji="💍",
        category="ring",
        buy_price=5000,
        description="Dùng để cầu hôn người chơi khác (/propose @user).",
    ),
    "ring_diamond": ItemDef(
        id="ring_diamond",
        name="Nhẫn Kim Cương Hoàng Gia",
        emoji="👑",
        category="ring",
        buy_price=50000,
        description="Nhẫn cưới cao cấp, tặng +100 điểm thân mật khi kết hôn.",
    ),

    # --- Vật phẩm tiêu hao ---
    "cookie": ItemDef(
        id="cookie",
        name="Bánh Quy May Mắn",
        emoji="🍪",
        category="consumable",
        buy_price=100,
        description="Tặng cho bạn bè để tăng thiện cảm và hoàn thành nhiệm vụ.",
    ),
}

# Danh sách World Boss xuất hiện ngẫu nhiên trong nhóm chat
WORLD_BOSSES_POOL = [
    {"name": "Cổ Long Hắc Ám", "emoji": "🐉", "base_hp": 35000, "reward_pool": 40000},
    {"name": "Vua Hải Tặc Kraken", "emoji": "🐙", "base_hp": 45000, "reward_pool": 55000},
    {"name": "Ác Quỷ Bóng Đêm", "emoji": "👹", "base_hp": 60000, "reward_pool": 75000},
    {"name": "Titan Hư Không", "emoji": "🗿", "base_hp": 80000, "reward_pool": 100000},
]
