from dataclasses import dataclass
from typing import Dict, List


@dataclass(frozen=True)
class WeaponDef:
    id: str
    name: str
    emoji: str
    wp_cost: int           # Năng lượng WP tiêu hao khi kích hoạt kỹ năng
    skill_type: str        # 'strike', 'magic_aoe', 'lifesteal', 'heal', 'shield', 'crit'
    base_power: float      # Hệ số sát thương / hồi phục
    description: str


WEAPONS_LIST: List[WeaponDef] = [
    WeaponDef(
        id="great_sword",
        name="Đại Kiếm",
        emoji="🗡️",
        wp_cost=45,
        skill_type="strike",
        base_power=1.65,
        description="Chém mạnh gây sát thương vật lý cực lớn lên 1 mục tiêu.",
    ),
    WeaponDef(
        id="arcane_staff",
        name="Trượng Huyền Bí",
        emoji="🪄",
        wp_cost=55,
        skill_type="magic_aoe",
        base_power=0.85,
        description="Phóng sóng phép thuật gây sát thương lên toàn bộ đội hình địch.",
    ),
    WeaponDef(
        id="vampire_fang",
        name="Nanh Huyết Tộc",
        emoji="🩸",
        wp_cost=50,
        skill_type="lifesteal",
        base_power=1.30,
        description="Gây sát thương vật lý và hồi lại 45% lượng sát thương gây ra thành HP.",
    ),
    WeaponDef(
        id="healing_staff",
        name="Quyền Trượng Sinh Mệnh",
        emoji="🌿",
        wp_cost=50,
        skill_type="heal",
        base_power=1.20,
        description="Hồi phục lượng lớn HP cho đồng đội có máu thấp nhất.",
    ),
    WeaponDef(
        id="aegis_shield",
        name="Khiên Aegis",
        emoji="🛡️",
        wp_cost=40,
        skill_type="shield",
        base_power=1.10,
        description="Tạo lá chắn hấp thụ sát thương và phản lại 25% đòn đánh.",
    ),
    WeaponDef(
        id="assassin_dagger",
        name="Song Đao Bóng Đêm",
        emoji="⚔️",
        wp_cost=45,
        skill_type="crit",
        base_power=1.45,
        description="Có 40% tỷ lệ chí mạng gây x2 sát thương xuyên giáp.",
    ),
]

WEAPONS_BY_ID: Dict[str, WeaponDef] = {w.id: w for w in WEAPONS_LIST}

# Phẩm chất vũ khí & hệ số thưởng
WEAPON_RARITY_MULTIPLIER: Dict[str, float] = {
    "common":   1.00,
    "uncommon": 1.15,
    "rare":     1.30,
    "epic":     1.55,
    "mythical": 1.85,
    "fabled":   2.25,
}

# Mảnh vũ khí nhận được khi phân rã (/dismantle)
WEAPON_DISMANTLE_SHARDS: Dict[str, int] = {
    "common":   5,
    "uncommon": 15,
    "rare":     40,
    "epic":     120,
    "mythical": 350,
    "fabled":   1000,
}
