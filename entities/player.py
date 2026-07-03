import math
import pygame
from settings import FPS, SPAWN_PROTECTION_FRAMES
from config import ATTRIBUTE_FORMULAS
from combat.damage_calculator import calculate_incoming_damage, calculate_reflected_damage
from combat.xp_calculator import exp_for_next_level
from entities.hitbox import CircleHitbox


class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.attribute_levels = {}

        self.max_health = 100
        self.health = 100
        self.armor = 0.0
        self.health_regen = 10
        self.attack_damage = 15
        self.armor_penetration = 0.0
        self.attack_speed = 0.05
        self.movement_speed = 4.0
        self.energy_pool = 120
        self.energy = 120
        self.energy_regen = 6
        self.energy_cost = 1
        self.blocking = 50
        self.damage_reflection = 0.0
        self.life_steal = 0.0
        self.crit_chance = 0.0
        self.crit_power = 1.0

        self.level = 1
        self.experience = 0
        self.experience_to_next = 100
        self.skill_points = 0
        self.kills = 0

        self.radius = self.max_health / 5

        self.arm_attack = False
        self.arm_attack_progress = 0
        self.arm_offset = 0
        self.arm_arc = 0
        self.arm_side = 0
        self.arm_ball_radius = self.attack_damage
        self.arm_max_offset = self.radius * 1.5
        self.swing_trail = []

        self.is_blocking = False
        self.spawn_timer = SPAWN_PROTECTION_FRAMES
        self.energy_timer = 0
        self.hit_bots = set()
        self.mouse_world = (0.0, 0.0)

    @staticmethod
    def compute_value(formula, level):
        base = formula["base"]
        growth = formula["growth"]
        if formula["type"] == "linear":
            return base + growth * level
        elif formula["type"] == "rational":
            m = formula.get("max_added", 1)
            g = growth
            if m <= 0:
                return base
            return base + m - 1.0 / (1.0 / m + g * level)
        return base

    def recalculate_attributes(self):
        for attr_key, formula in ATTRIBUTE_FORMULAS.items():
            level = self.attribute_levels.get(attr_key, 0)
            value = self.compute_value(formula, level)
            setattr(self, formula["target"], value)
        old_health_ratio = self.health / max(self.max_health, 1)
        self.radius = self.max_health / 5
        self.health = self.max_health * old_health_ratio
        self.energy = min(self.energy, self.energy_pool)
        self.arm_ball_radius = self.attack_damage
        self.arm_max_offset = self.radius * 1.5

    def upgrade_skill(self, attr):
        if self.skill_points > 0 and attr in ATTRIBUTE_FORMULAS:
            self.attribute_levels[attr] = self.attribute_levels.get(attr, 0) + 1
            self.skill_points -= 1
            formula = ATTRIBUTE_FORMULAS[attr]
            if formula["target"] == "energy_pool":
                self.energy += 10
            elif formula["target"] == "max_health":
                old_hp = self.max_health
                self.recalculate_attributes()
                self.health += self.max_health - old_hp
                return True
            self.recalculate_attributes()
            return True
        return False

    def apply_skills(self, skills_dict):
        for cat, skills in skills_dict.items():
            for attr in skills:
                if attr in ATTRIBUTE_FORMULAS:
                    current = self.attribute_levels.get(attr, 0)
                    self.attribute_levels[attr] = current + 1
        self.recalculate_attributes()
        self.health = self.max_health
        self.energy = self.energy_pool

    def move(self, keys, map_w, map_h):
        dx, dy = 0, 0
        if keys[pygame.K_w]:
            dy -= 1
        if keys[pygame.K_s]:
            dy += 1
        if keys[pygame.K_a]:
            dx -= 1
        if keys[pygame.K_d]:
            dx += 1
        if dx != 0 or dy != 0:
            length = math.sqrt(dx * dx + dy * dy)
            speed = self.movement_speed * (0.7 if self.is_blocking else 1.0)
            self.x += (dx / length) * speed
            self.y += (dy / length) * speed

    def gain_experience(self, amount, current_zone):
        if self.level >= current_zone.max_level:
            return False
        self.experience += amount
        leveled = False
        while self.experience >= self.experience_to_next:
            self.level_up()
            leveled = True
            if self.level >= current_zone.max_level:
                break
        return leveled

    def level_up(self):
        self.level += 1
        self.experience -= self.experience_to_next
        self.experience_to_next = exp_for_next_level(self.experience_to_next)
        self.skill_points += 1

    def start_attack(self):
        if not self.arm_attack and self.energy >= self.energy_cost:
            self.arm_attack = True
            self.arm_attack_progress = 0
            self.arm_side = 1 - self.arm_side
            self.energy -= self.energy_cost
            self.hit_bots.clear()
            self.swing_trail = []

    def update_attack(self):
        if self.arm_attack:
            speed = max(0.02, self.attack_speed)

            if self.arm_attack_progress < 0.5:
                t = self.arm_attack_progress / 0.5
                self.arm_offset = t * self.arm_max_offset
                self.arm_arc = t * 1
            else:
                t = (1 - self.arm_attack_progress) / 0.5
                self.arm_offset = t * self.arm_max_offset
                self.arm_arc = t * 1

            self.arm_attack_progress += speed

            if self.arm_attack_progress >= 1:
                self.arm_attack = False
                self.arm_offset = 0
                self.arm_arc = 0
                self.swing_trail = []
            elif self.arm_attack_progress >= 0.3 and self.arm_attack_progress <= 0.7:
                mx, my = self.mouse_world
                angle = math.atan2(my - self.y, mx - self.x)
                angles = [angle - math.pi / 3, angle + math.pi / 3]
                for i, arm_angle in enumerate(angles):
                    if i != self.arm_side:
                        continue
                    arc_sign = 1 if i == 0 else -1
                    arc_effect = arc_sign * math.radians(60) * self.arm_arc
                    final_angle = arm_angle + arc_effect
                    base_dist = self.radius + 15
                    offset = self.arm_offset
                    fx = self.x + (base_dist + offset) * math.cos(final_angle)
                    fy = self.y + (base_dist + offset) * math.sin(final_angle)
                    self.swing_trail.append((fx, fy, self.arm_ball_radius))

    def update_energy(self):
        self.energy_timer += 1
        interval = max(30, int(3 * FPS - self.energy_regen * 5))
        if self.energy_timer >= interval:
            self.energy_timer = 0
            if not self.arm_attack:
                self.energy = min(self.energy_pool, self.energy + self.energy_regen)

    def update_regen(self):
        if self.spawn_timer > 0:
            self.spawn_timer -= 1
        self.health = min(self.max_health, self.health + self.health_regen / FPS)

    def take_damage(self, raw_damage, armor_pen=0.0):
        if self.spawn_timer > 0:
            return 0, 0
        final_damage = calculate_incoming_damage(raw_damage, armor_pen, self.armor, self.blocking, self.is_blocking)
        self.health -= final_damage
        reflected = calculate_reflected_damage(final_damage, self.damage_reflection)
        return reflected, final_damage



    @property
    def body_hitbox(self):
        return CircleHitbox(self.x, self.y, self.radius)

    def get_fist_hitbox(self):
        if not self.arm_attack:
            return None
        mx, my = self.mouse_world
        angle = math.atan2(my - self.y, mx - self.x)
        angles = [angle - math.pi / 3, angle + math.pi / 3]
        for i, arm_angle in enumerate(angles):
            if i != self.arm_side:
                continue
            base_dist = self.radius + self.arm_ball_radius + 3
            arc_sign = 1 if i == 0 else -1
            arc_effect = arc_sign * math.radians(60) * self.arm_arc
            offset = self.arm_offset
            final_angle = arm_angle + arc_effect
            fx = self.x + (base_dist + offset) * math.cos(final_angle)
            fy = self.y + (base_dist + offset) * math.sin(final_angle)
            return CircleHitbox(fx, fy, self.arm_ball_radius)
        return None
