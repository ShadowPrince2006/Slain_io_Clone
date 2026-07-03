import math
import random
import pygame
from config import FOOD_RADIUS, FOOD_COLOR_RANGE, FOOD_SPECIAL_CHANCE, FOOD_SPECIAL_RADIUS, FOOD_SPECIAL_COLOR, FOOD_SPECIAL_XP_MULT
from entities.hitbox import CircleHitbox


class Food:
    def __init__(self, x, y, color=None):
        self.x = x
        self.y = y
        self.is_special = random.random() < FOOD_SPECIAL_CHANCE
        if self.is_special:
            self.color = FOOD_SPECIAL_COLOR
            self.radius = FOOD_SPECIAL_RADIUS
            self.xp_mult = FOOD_SPECIAL_XP_MULT
            self.pulse = 0
        else:
            self.color = color or (
                random.randint(*FOOD_COLOR_RANGE),
                random.randint(*FOOD_COLOR_RANGE),
                random.randint(*FOOD_COLOR_RANGE),
            )
            self.radius = FOOD_RADIUS
            self.xp_mult = 1.0
            self.pulse = 0

    @property
    def body_hitbox(self):
        return CircleHitbox(self.x, self.y, self.radius)

    def draw(self, screen, cam_x, cam_y, scale=1.0):
        sx = (self.x - cam_x) * scale
        sy = (self.y - cam_y) * scale
        r = int(self.radius * scale)

        if self.is_special:
            self.pulse += 0.05
            glow = int(4 + 3 * math.sin(self.pulse))
            glow_surf = pygame.Surface((r * 2 + glow * 2, r * 2 + glow * 2), pygame.SRCALPHA)
            alpha = int(80 + 60 * math.sin(self.pulse * 1.5))
            pygame.draw.circle(glow_surf, (255, 215, 0, alpha),
                               (r + glow, r + glow), r + glow)
            screen.blit(glow_surf, (int(sx - r - glow), int(sy - r - glow)))

        pygame.draw.circle(screen, self.color, (int(sx), int(sy)), r)
        if self.is_special:
            pygame.draw.circle(screen, (255, 255, 200), (int(sx), int(sy)), r, 2)
