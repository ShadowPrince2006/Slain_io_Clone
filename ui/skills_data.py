from config import SKILL_CATEGORIES

selected_skills = {
    "Defence": ["max_health", "armor", "health_regen"],
    "Offence": ["attack_damage", "armor_penetration", "attack_speed"],
    "Special": ["movement_speed", "energy_pool", "energy_regen"],
}

DISPLAY_NAMES = {attr: name for group in SKILL_CATEGORIES.values() for name, attr in group}
