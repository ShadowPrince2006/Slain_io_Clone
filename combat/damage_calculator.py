import random
from config import ZONE_LEVEL_MULTIPLIER


def calculate_incoming_damage(raw_damage, bot_armor_pen, player_armor, player_blocking, player_is_blocking):
    effective_armor = max(0, player_armor - player_armor * bot_armor_pen)
    reduction = effective_armor / (effective_armor + 100)
    if player_is_blocking:
        reduction = max(reduction, player_blocking / 100)
    final_damage = raw_damage * (1 - reduction)
    return final_damage


def calculate_reflected_damage(final_damage, damage_reflection):
    return damage_reflection * final_damage


def calculate_player_attack(player, bot_armor_pen):
    damage = player.attack_damage
    is_crit = random.random() < player.crit_chance
    if is_crit:
        damage *= (1 + player.crit_power)
    bot_resist = max(0, 1 - bot_armor_pen * 0.5)
    player_pen_factor = 1 - player.armor_penetration
    damage *= max(0.1, bot_resist * player_pen_factor)
    healed = damage * player.life_steal
    return damage, is_crit, healed


def calculate_food_xp(zone_number, base_xp):
    return base_xp * zone_number


def calculate_kill_xp(kill_xp_base, current_zone_number, bot_zone_number, player_level, weak_penalty, strong_bonus):
    zone_recommended = bot_zone_number * ZONE_LEVEL_MULTIPLIER
    level_diff = player_level - zone_recommended
    xp_mult = 1.0
    if level_diff > 5:
        xp_mult = max(0.1, weak_penalty)
    elif level_diff < -3:
        xp_mult = 1 + abs(level_diff) * strong_bonus
    return int(kill_xp_base * current_zone_number * xp_mult)
