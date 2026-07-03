# ─── Екран ───────────────────────────────────────────
WIDTH, HEIGHT = 1280, 720
FPS = 60

# ─── Карта ───────────────────────────────────────────
GRID_SIZE = 200

# ─── Кольори ─────────────────────────────────────────
WHITE = (255, 255, 255)
TEXT_BLACK = (60, 60, 60)
TEXT_GRAY = (127, 127, 127)

MENU_BG = (103, 125, 108)
MENU_BORDER = (220, 220, 220)
MENU_GRID = (100, 100, 100)
BTN_PLAY = (63, 171, 59)
BTN_SKILLS = (57, 93, 149)

GAME_BORDER = (99, 113, 103)
GAME_GRID = (103, 125, 108)

PLAYER_COLOR = (200, 200, 200)
ARM_BALL = (60, 60, 60)

COLOR_DEFENCE = (128, 128, 128)
COLOR_OFFENCE = (255, 105, 180)
COLOR_SPECIAL = (255, 255, 153)

GROUP_COLORS = {
    "Defence": COLOR_DEFENCE,
    "Offence": COLOR_OFFENCE,
    "Special": COLOR_SPECIAL,
}

BASE_ZONE_COLORS = [
    None,
    (196, 246, 220),
    (246, 237, 237),
    (210, 223, 246),
    (183, 205, 246),
    (234, 221, 246),
    (221, 194, 246),
    (200, 180, 220),
    (180, 200, 200),
    (220, 200, 180),
    (200, 220, 180),
]

def get_zone_color(zone_number):
    if zone_number < len(BASE_ZONE_COLORS):
        return BASE_ZONE_COLORS[zone_number]
    import random
    r = (zone_number * 37 + 50) % 256
    g = (zone_number * 53 + 100) % 256
    b = (zone_number * 71 + 150) % 256
    return (max(140, r), max(140, g), max(140, b))

# ─── Ігрова механіка ─────────────────────────────────
SPAWN_PROTECTION_FRAMES = 180

# ─── Генерація зон ───────────────────────────────────
ZONE_START_SIZE = (2000, 2000)
ZONE_SIZE_INCREMENT = 250
ZONE_START_NUMBER = 1
ZONE_LEVEL_MULTIPLIER = 15
ZONE_NEXT_LEVEL_OFFSET = 5
ZONE_BASE_LEVEL_REQ = 1

# ─── Формули атрибутів ──────────────────────────────
# target: який аттрибут гравця змінюємо
# type: "linear" (base + growth * level) або "rational" (base + max_added - 1/(1/max_added + growth*level))
ATTRIBUTE_FORMULAS = {
    "max_health":       {"target": "max_health",      "base": 100, "growth": 25,    "type": "linear"},
    "armor":            {"target": "armor",            "base": 0,   "growth": 0.17, "max_added": 0.99, "type": "rational"},
    "health_regen":     {"target": "health_regen",     "base": 10,  "growth": 0.48, "max_added": 0.20, "type": "rational"},
    "attack_damage":    {"target": "attack_damage",    "base": 15,  "growth": 2,     "type": "linear"},
    "armor_penetration":{"target": "armor_penetration","base": 0,   "growth": 0.09, "max_added": 0.99, "type": "rational"},
    "attack_speed":     {"target": "attack_speed",     "base": 0.05,"growth": 0.01,  "type": "linear"},
    "movement_speed":   {"target": "movement_speed",   "base": 4.0, "growth": 0.3,   "type": "linear"},
    "energy_pool":      {"target": "energy_pool",      "base": 10, "growth": 2,     "type": "linear"},
    "energy_regen":     {"target": "energy_regen",     "base": 4,   "growth": 2,     "type": "linear"},
    "blocking":         {"target": "blocking",         "base": 50,  "growth": 0.27, "max_added": 0.40, "type": "rational"},
    "damage_reflection":{"target": "damage_reflection","base": 0,   "growth": 0.07, "max_added": 0.99, "type": "rational"},
    "life_steal":       {"target": "life_steal",       "base": 0,   "growth": 0.06, "max_added": 0.99, "type": "rational"},
    "crit_chance":      {"target": "crit_chance",      "base": 0,   "growth": 0.03,  "type": "linear"},
    "crit_power":       {"target": "crit_power",       "base": 1.0, "growth": 0.2,   "type": "linear"},
}

# ─── Типи монстрів ───────────────────────────────────
MONSTER_TYPES = {
    "Crasher": {"color": (200, 60, 60), "radius": 20, "speed": 2.5, "health": 80, "damage": 12, "aggressive": True},
    "Slasher": {"color": (60, 100, 200), "radius": 20, "speed": 3.5, "health": 60, "damage": 8, "aggressive": True},
    "Snake":   {"color": (160, 60, 200), "radius": 20, "speed": 3.0, "health": 40, "damage": 6, "aggressive": False},
}

MONSTER_TYPES_ELITE = {
    "Berserker": {"color": (200, 40, 40), "radius": 20, "speed": 3.0, "health": 150, "damage": 25, "aggressive": True},
    "Mage":      {"color": (40, 40, 180), "radius": 20, "speed": 2.0, "health": 40, "damage": 20, "aggressive": True},
    "Worm":      {"color": (40, 180, 40), "radius": 20, "speed": 4.0, "health": 100, "damage": 15, "aggressive": False},
}

# Які монстри доступні на кожній зоні (ключ = номер зони)
MONSTER_POOL = {
    1: ["Crasher", "Slasher"],
    2: ["Crasher", "Slasher", "Snake"],
    3: ["Crasher", "Slasher", "Snake"],
    4: ["Slasher", "Snake", "Berserker"],
}

MONSTER_POOL_DEFAULT = ["Crasher", "Slasher", "Snake"]

def get_monsters_for_zone(zone_number):
    if zone_number in MONSTER_POOL:
        return MONSTER_POOL[zone_number]
    extra_types = []
    if zone_number >= 5:
        extra_types.append("Berserker")
    if zone_number >= 7:
        extra_types.append("Mage")
    if zone_number >= 9:
        extra_types.append("Worm")
    return MONSTER_POOL_DEFAULT + extra_types

# ─── Скіли ────────────────────────────────────────────
SKILL_CATEGORIES = {
    "Defence": [
        ("Maximum Health", "max_health"),
        ("Armor", "armor"),
        ("Health Regeneration", "health_regen"),
        ("Blocking", "blocking"),
    ],
    "Offence": [
        ("Attack Damage", "attack_damage"),
        ("Armor Penetration", "armor_penetration"),
        ("Attack Speed", "attack_speed"),
        ("Critical Chance", "crit_chance"),
        ("Critical Power", "crit_power"),
    ],
    "Special": [
        ("Movement Speed", "movement_speed"),
        ("Energy Pool", "energy_pool"),
        ("Energy Regeneration", "energy_regen"),
        ("Damage Reflection", "damage_reflection"),
        ("Life Stealing", "life_steal"),
    ],
}

DISPLAY_NAMES = {attr: name for group in SKILL_CATEGORIES.values() for name, attr in group}

# ─── Спавн ботів ─────────────────────────────────────
BOT_RESPAWN_INTERVAL = 600
BOT_BASE_COUNT = 3
BOT_COUNT_PER_ZONE = 1
BOT_MIN_COUNT = 2
BOT_AGGRO_LIMIT = 3
BOT_HP_SCALE_PER_ZONE = 8
BOT_DMG_SCALE_PER_ZONE = 2
BOT_SPEED_SCALE_PER_ZONE = 0.15

# ─── Досвід ──────────────────────────────────────────
FOOD_XP_BASE = 12
KILL_XP_BASE = 60
XP_FORMULA_MULT = 1.12
XP_LEVEL_CAP_BONUS = 1.5
XP_WEAK_MONSTER_PENALTY = 0.5
STRONG_MONSTER_BONUS = 0.15

# ─── Їжа ─────────────────────────────────────────────
FOOD_RADIUS = 10
FOOD_SPAWN_INTERVAL = 15
FOOD_MAX_COUNT = 300
FOOD_COLOR_RANGE = (180, 255)
FOOD_SPECIAL_CHANCE = 0.02
FOOD_SPECIAL_RADIUS = 16
FOOD_SPECIAL_COLOR = (255, 215, 0)
FOOD_SPECIAL_XP_MULT = 3.0
