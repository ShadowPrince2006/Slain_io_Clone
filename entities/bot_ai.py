import math
import random
import pygame


def update_arm(bot):
    if bot.arm_attack:
        speed = 0.05
        if bot.arm_attack_progress < 0.5:
            t = bot.arm_attack_progress / 0.5
            bot.arm_offset = t * bot.radius * 1.5
            bot.arm_arc = t * 1
        else:
            t = (1 - bot.arm_attack_progress) / 0.5
            bot.arm_offset = t * bot.radius * 1.5
            bot.arm_arc = t * 1
        bot.arm_attack_progress += speed
        if bot.arm_attack_progress >= 1:
            bot.arm_attack = False
            bot.arm_offset = 0
            bot.arm_arc = 0


def clamp_position(bot):
    margin = bot.radius + 10
    b = bot.zone_bounds
    bot.x = max(b["x"] + margin, min(bot.x, b["x"] + b["w"] - margin))
    bot.y = max(b["y"] + margin, min(bot.y, b["y"] + b["h"] - margin))


class BotAI:
    def update(self, bot, player, dist, in_vision):
        raise NotImplementedError


class CrasherAI(BotAI):
    def update(self, bot, player, dist, in_vision):
        bot.blink_toggle += 1
        if bot.is_dashing:
            bot.dash_duration -= 1
            bot.x += bot.dash_dir_x * bot.dash_speed
            bot.y += bot.dash_dir_y * bot.dash_speed
            clamp_position(bot)
            if bot.dash_duration <= 0 or bot.cooldown > 0:
                bot.is_dashing = False
                bot.dash_timer = random.randint(60, 150)
        elif bot.is_charging:
            bot.charge_counter -= 1
            if bot.charge_counter <= 0:
                bot.is_charging = False
                bot.is_dashing = True
                bot.dash_duration = 30
                if dist > 0:
                    bot.dash_dir_x = (player.x - bot.x) / dist
                    bot.dash_dir_y = (player.y - bot.y) / dist
        elif in_vision:
            bot.dash_timer -= 1
            dash_range = bot.vision_radius * (0.6 if bot.monster_type == "Berserker" else 0.8)
            if bot.dash_timer <= 0 and dist > bot.radius * 3 and dist < dash_range:
                bot.is_charging = True
                bot.charge_counter = bot.charge_time
                if dist > 0:
                    bot.dash_dir_x = (player.x - bot.x) / dist
                    bot.dash_dir_y = (player.y - bot.y) / dist
            else:
                melee_range = bot.radius + player.radius + 25
                if dist > melee_range:
                    move_towards(bot, player.x, player.y)
                else:
                    bot.circle_angle += 0.08 * bot.strafe_dir
                    orbit_x = player.x + math.cos(bot.circle_angle) * melee_range * 0.7
                    orbit_y = player.y + math.sin(bot.circle_angle) * melee_range * 0.7
                    move_towards(bot, orbit_x, orbit_y)
                    if dist <= bot.radius + player.radius + 15 and not bot.arm_attack:
                        bot.start_attack()
        else:
            bot.dash_timer -= 1
            if bot.dash_timer < 0:
                bot.dash_timer = 0


class BerserkerAI(CrasherAI):
    pass


class SlasherAI(BotAI):
    def update(self, bot, player, dist, in_vision):
        if not in_vision:
            return
        if bot.is_dodging:
            bot.x += bot.dodge_dir_x * bot.dodge_speed
            bot.y += bot.dodge_dir_y * bot.dodge_speed
            bot.dodge_duration -= 1
            if bot.dodge_duration <= 0:
                bot.is_dodging = False
            return
        melee_range = bot.radius + player.radius + 25
        if dist < melee_range * 0.8 and bot.dodge_cooldown <= 0 and random.random() < 0.02:
            bot.is_dodging = True
            bot.dodge_duration = 10
            bot.dodge_cooldown = 90
            if dist > 0:
                bot.dodge_dir_x = -(player.x - bot.x) / dist
                bot.dodge_dir_y = -(player.y - bot.y) / dist
            return
        if dist > melee_range:
            move_towards(bot, player.x, player.y)
        else:
            bot.circle_angle += 0.08 * bot.strafe_dir
            orbit_x = player.x + math.cos(bot.circle_angle) * melee_range * 0.7
            orbit_y = player.y + math.sin(bot.circle_angle) * melee_range * 0.7
            move_towards(bot, orbit_x, orbit_y)
            if dist <= bot.radius + player.radius + 15 and not bot.arm_attack:
                bot.start_attack()


class SnakeAI(BotAI):
    def update(self, bot, player, dist, in_vision):
        if not in_vision:
            return
        melee_range = bot.radius + player.radius + 25
        if dist > melee_range:
            move_towards(bot, player.x, player.y)
        else:
            bot.circle_angle += 0.08 * bot.strafe_dir
            orbit_x = player.x + math.cos(bot.circle_angle) * melee_range * 0.7
            orbit_y = player.y + math.sin(bot.circle_angle) * melee_range * 0.7
            move_towards(bot, orbit_x, orbit_y)
            if dist <= bot.radius + player.radius + 15 and not bot.arm_attack:
                bot.start_attack()
        prev_x, prev_y = bot.x, bot.y
        time = pygame.time.get_ticks() * 0.001
        for i, seg in enumerate(bot.segments):
            dx = prev_x - seg["x"]
            dy = prev_y - seg["y"]
            d = math.hypot(dx, dy)
            target_dist = seg["radius"] * 2.2
            if d > 1:
                move_factor = 0.15 if d > target_dist * 1.5 else 0.08
                seg["x"] += dx * move_factor
                seg["y"] += dy * move_factor
            wave_amp = 15 + i * 2
            seg["y"] += math.sin(time * 3 + i * 0.8 + seg["phase"]) * 0.5
            prev_x, prev_y = seg["x"], seg["y"]


class MageAI(BotAI):
    def update(self, bot, player, dist, in_vision):
        if not in_vision:
            return
        melee_range = bot.radius + player.radius + 25
        if dist > melee_range:
            move_towards(bot, player.x, player.y)
        else:
            bot.circle_angle += 0.08 * bot.strafe_dir
            orbit_x = player.x + math.cos(bot.circle_angle) * melee_range * 0.7
            orbit_y = player.y + math.sin(bot.circle_angle) * melee_range * 0.7
            move_towards(bot, orbit_x, orbit_y)
            if dist <= bot.radius + player.radius + 15 and not bot.arm_attack:
                bot.start_attack()


class WormAI(BotAI):
    def update(self, bot, player, dist, in_vision):
        if not in_vision:
            return
        melee_range = bot.radius + player.radius + 25
        if dist > melee_range:
            move_towards(bot, player.x, player.y)
        else:
            bot.circle_angle += 0.08 * bot.strafe_dir
            orbit_x = player.x + math.cos(bot.circle_angle) * melee_range * 0.7
            orbit_y = player.y + math.sin(bot.circle_angle) * melee_range * 0.7
            move_towards(bot, orbit_x, orbit_y)
            if dist <= bot.radius + player.radius + 15 and not bot.arm_attack:
                bot.start_attack()
        prev_x, prev_y = bot.x, bot.y
        for i, seg in enumerate(bot.segments):
            dx = prev_x - seg["x"]
            dy = prev_y - seg["y"]
            d = math.hypot(dx, dy)
            if d > seg["radius"] * 2:
                seg["x"] += dx * 0.1
                seg["y"] += dy * 0.1
            prev_x, prev_y = seg["x"], seg["y"]


AI_MAP = {
    "Crasher": CrasherAI(),
    "Berserker": BerserkerAI(),
    "Slasher": SlasherAI(),
    "Snake": SnakeAI(),
    "Mage": MageAI(),
    "Worm": WormAI(),
}


def move_towards(bot, target_x, target_y):
    dx = target_x - bot.x
    dy = target_y - bot.y
    dist = math.sqrt(dx ** 2 + dy ** 2)
    if dist > 5:
        bot.x += (dx / dist) * bot.speed
        bot.y += (dy / dist) * bot.speed
