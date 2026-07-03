import math
import random
from config import MONSTER_TYPES, MONSTER_TYPES_ELITE, BOT_HP_SCALE_PER_ZONE, BOT_DMG_SCALE_PER_ZONE, BOT_SPEED_SCALE_PER_ZONE
from entities.hitbox import CircleHitbox
from entities.bot_ai import AI_MAP, update_arm, clamp_position


class Bot:
    def __init__(self, x, y, zone_number=1, monster_type="Crasher", zone_bounds=None):
        self.x = x
        self.y = y
        self.zone_number = zone_number
        self.monster_type = monster_type
        self.zone_bounds = zone_bounds or {"x": 0, "y": 0, "w": 2000, "h": 2000}

        all_types = {**MONSTER_TYPES, **MONSTER_TYPES_ELITE}
        t = all_types.get(monster_type, MONSTER_TYPES["Crasher"])
        self.base_color = t["color"]
        self.color = t["color"]
        zone_mult = 1 + (zone_number - 1) * 0.10
        self.radius = int(t["radius"] * zone_mult)
        self.speed = t["speed"] + zone_number * BOT_SPEED_SCALE_PER_ZONE
        self.health = int((t["health"] + zone_number * BOT_HP_SCALE_PER_ZONE) * zone_mult)
        self.max_health = self.health
        self.attack_damage = int((t["damage"] + zone_number * BOT_DMG_SCALE_PER_ZONE) * zone_mult)
        self.vision_radius = self.radius * 24
        self.aggressive = t["aggressive"]
        self.look_angle = 0.0

        self.arm_attack = False
        self.arm_attack_progress = 0
        self.arm_offset = 0
        self.arm_arc = 0
        self.arm_side = 0
        self.cooldown = 0
        self.max_cooldown = 30

        self.segments = []
        if monster_type in ("Snake", "Worm"):
            seg_count = 3 + min(zone_number, 10)
            for i in range(seg_count):
                self.segments.append({
                    "x": x - (i + 1) * self.radius * 2.2,
                    "y": y + random.uniform(-10, 10),
                    "radius": self.radius * (1 - i * 0.08),
                    "phase": random.uniform(0, math.pi * 2),
                })

        self.dash_timer = random.randint(60, 150)
        self.dash_duration = 0
        self.is_charging = False
        self.is_dashing = False
        self.dash_speed = 12
        self.charge_time = 30
        self.charge_counter = 0
        self.dash_dir_x = 0
        self.dash_dir_y = 0
        self.blink_toggle = 0

        self.dodge_cooldown = 0
        self.dodge_dir_x = 0
        self.dodge_dir_y = 0
        self.is_dodging = False
        self.dodge_duration = 0
        self.dodge_speed = 8

        self.circle_angle = random.uniform(0, math.pi * 2)
        self.strafe_dir = 1 if random.random() < 0.5 else -1
        self.state_timer = random.randint(60, 180)

        self.elite_glow = monster_type in MONSTER_TYPES_ELITE

    def start_attack(self):
        if not self.arm_attack:
            self.arm_attack = True
            self.arm_attack_progress = 0
            self.arm_side = 1 - self.arm_side

    def update(self, player, aggro=True):
        dist = math.hypot(player.x - self.x, player.y - self.y)
        self.look_angle = math.atan2(player.y - self.y, player.x - self.x)

        in_vision = dist <= self.vision_radius

        if not aggro and not self.arm_attack:
            if self.monster_type != "Snake":
                return

        if self.cooldown > 0:
            self.cooldown -= 1
        if self.dodge_cooldown > 0:
            self.dodge_cooldown -= 1

        ai = AI_MAP.get(self.monster_type)
        if ai is not None:
            ai.update(self, player, dist, in_vision)

        update_arm(self)
        clamp_position(self)

    def can_deal_damage(self):
        if self.monster_type in ("Crasher", "Berserker") and self.is_dashing:
            return True
        return self.arm_attack and self.arm_attack_progress >= 0.5 and self.cooldown == 0

    def get_damage(self):
        base = self.attack_damage
        if self.monster_type == "Crasher" and self.is_dashing:
            return int(base * 3)
        return int(base)

    def get_armor_penetration(self):
        if self.monster_type in ("Crasher", "Berserker"):
            return 0.0
        elif self.monster_type == "Slasher":
            return 0.2
        elif self.monster_type == "Snake":
            return 0.0
        elif self.monster_type == "Mage":
            return 0.4
        elif self.monster_type == "Worm":
            return 0.3
        return 0.0



    @property
    def body_hitbox(self):
        return CircleHitbox(self.x, self.y, self.radius)
