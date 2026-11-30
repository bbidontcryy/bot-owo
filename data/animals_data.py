from dataclasses import dataclass
from typing import Dict, List


@dataclass(frozen=True)
class AnimalDef:
    id: str
    name: str
    emoji: str
    rarity: str
    hp: int
    wp: int
    strength: int
    magic: int
    pr: int  # Physical Resistance
    mr: int  # Magic Resistance


ANIMALS_LIST: List[AnimalDef] = [
    # --- COMMON ---
    AnimalDef("bee",       "Ong Mật",       "🐝", "common",   80,  40, 14, 10, 8,  8),
    AnimalDef("bug",       "Bọ Cánh Cứng",  "🐛", "common",   85,  35, 12, 8,  12, 8),
    AnimalDef("snail",     "Ốc Sên",        "🐌", "common",   100, 30, 10, 10, 16, 12),
    AnimalDef("chick",     "Gà Con",        "🐣", "common",   75,  45, 13, 14, 7,  9),
    AnimalDef("mouse",     "Chuột Nhắt",    "🐭", "common",   78,  45, 15, 11, 8,  8),
    AnimalDef("rabbit",    "Thỏ Trắng",     "🐰", "common",   82,  50, 14, 13, 9,  10),

    # --- UNCOMMON ---
    AnimalDef("cat",       "Mèo Mun",       "🐱", "uncommon", 105, 60, 18, 16, 12, 12),
    AnimalDef("dog",       "Cún Cưng",      "🐶", "uncommon", 115, 55, 20, 12, 14, 11),
    AnimalDef("fox",       "Cáo Lửa",       "🦊", "uncommon", 100, 70, 17, 22, 11, 15),
    AnimalDef("frog",      "Ếch Xanh",      "🐸", "uncommon", 110, 65, 16, 19, 13, 14),
    AnimalDef("pig",       "Heo Đất",       "🐷", "uncommon", 130, 45, 19, 10, 18, 12),

    # --- RARE ---
    AnimalDef("wolf",      "Sói Xám",       "🐺", "rare",     140, 75, 28, 18, 18, 15),
    AnimalDef("bear",      "Gấu Nâu",       "🐻", "rare",     175, 60, 30, 14, 24, 16),
    AnimalDef("owl",       "Cú Đêm",        "🦉", "rare",     125, 95, 18, 30, 14, 22),
    AnimalDef("boar",      "Lợn Rừng",      "🐗", "rare",     160, 65, 29, 15, 22, 14),
    AnimalDef("monkey",    "Khỉ Tinh Ranh", "🐵", "rare",     135, 85, 25, 24, 16, 18),

    # --- EPIC ---
    AnimalDef("tiger",     "Hổ Vằn",        "🐯", "epic",     195, 95,  38, 22, 24, 20),
    AnimalDef("lion",      "Sư Tử Vàng",    "🦁", "epic",     210, 90,  40, 24, 26, 22),
    AnimalDef("eagle",     "Đại Bàng",      "🦅", "epic",     175, 115, 34, 34, 20, 26),
    AnimalDef("shark",     "Cá Mập Trắng",  "🦈", "epic",     205, 85,  42, 20, 25, 18),
    AnimalDef("panda",     "Gấu Trúc Võ Sư","🐼", "epic",     225, 100, 35, 28, 30, 26),

    # --- MYTHICAL ---
    AnimalDef("unicorn",   "Kỳ Lân Ánh Sáng","🦄","mythical", 260, 150, 38, 52, 28, 38),
    AnimalDef("dragon",    "Hỏa Long",      "🐉", "mythical", 300, 140, 54, 48, 36, 34),
    AnimalDef("trex",      "Khủng Long Bạo Chúa","🦖","mythical", 320, 110, 58, 28, 40, 28),
    AnimalDef("phoenix",   "Phượng Hoàng",  "🐦‍🔥","mythical", 270, 165, 42, 56, 30, 40),

    # --- FABLED ---
    AnimalDef("kraken",    "Thủy Quái Kraken","🦑","fabled",  380, 190, 64, 62, 46, 46),
    AnimalDef("pegasus",   "Thiên Mã",      "🪽", "fabled",   350, 210, 58, 68, 42, 50),
    AnimalDef("cerberus",  "Chó Ba Đầu",    "🐕‍🦺","fabled",   400, 175, 72, 54, 50, 42),

    # --- SPECIAL ---
    AnimalDef("celestial_fox", "Cửu Vĩ Thiên Hồ", "✨🦊", "special", 460, 260, 78, 86, 56, 62),
    AnimalDef("void_dragon",   "Hư Không Cổ Long","🌌🐉", "special", 500, 240, 88, 80, 62, 58),
]

ANIMALS_BY_ID: Dict[str, AnimalDef] = {a.id: a for a in ANIMALS_LIST}

ANIMALS_BY_RARITY: Dict[str, List[AnimalDef]] = {}
for _animal in ANIMALS_LIST:
    ANIMALS_BY_RARITY.setdefault(_animal.rarity, []).append(_animal)
