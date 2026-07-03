import math
import random
import pygame


class ParticleSystem:
    def __init__(self):
        self.particles = []

    def emit(self, x, y, count, color, size_range=(2, 4), life=30, speed_range=(1, 3)):
        for _ in range(count):
            angle = math.radians(random.uniform(0, 360))
            spd = random.uniform(*speed_range)
            self.particles.append({
                "x": x, "y": y,
                "vx": math.cos(angle) * spd,
                "vy": math.sin(angle) * spd,
                "life": life + random.randint(-5, 5),
                "max_life": life,
                "color": color,
                "size": random.uniform(*size_range),
            })

    def emit_impact(self, x, y, color, size=4):
        for _ in range(5):
            angle = math.radians(random.uniform(0, 360))
            spd = random.uniform(2, 5)
            self.particles.append({
                "x": x, "y": y,
                "vx": math.cos(angle) * spd,
                "vy": math.sin(angle) * spd,
                "life": 12,
                "max_life": 12,
                "color": color,
                "size": size * random.uniform(0.5, 1.5),
            })

    def emit_trail(self, x, y, color, count=2):
        for _ in range(count):
            self.particles.append({
                "x": x + random.uniform(-3, 3),
                "y": y + random.uniform(-3, 3),
                "vx": random.uniform(-0.3, 0.3),
                "vy": random.uniform(-0.3, 0.3),
                "life": 15,
                "max_life": 15,
                "color": color,
                "size": random.uniform(1, 3),
            })

    def emit_level_up(self, x, y):
        for _ in range(20):
            angle = math.radians(random.uniform(0, 360))
            spd = random.uniform(3, 7)
            colors = [(255, 255, 100), (255, 200, 50), (255, 255, 200)]
            self.particles.append({
                "x": x, "y": y,
                "vx": math.cos(angle) * spd,
                "vy": math.sin(angle) * spd,
                "life": 30 + random.randint(0, 15),
                "max_life": 40,
                "color": random.choice(colors),
                "size": random.uniform(2, 5),
            })

    async def update(self):
        for p in self.particles[:]:
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            p["vx"] *= 0.95
            p["vy"] *= 0.95
            p["life"] -= 1
            if p["life"] <= 0:
                self.particles.remove(p)

    def draw(self, screen, cam_x, cam_y, scale):
        for p in self.particles:
            sx = (p["x"] - cam_x) * scale
            sy = (p["y"] - cam_y) * scale
            t = max(0, min(1, p["life"] / max(p["max_life"], 1)))
            c = p["color"]
            r = max(0, min(255, int(c[0])))
            g = max(0, min(255, int(c[1])))
            b = max(0, min(255, int(c[2])))
            alpha = int(255 * t)
            sz = max(1, int(p["size"] * t * scale))
            particle_surf = pygame.Surface((sz * 2, sz * 2), pygame.SRCALPHA)
            pygame.draw.circle(particle_surf, (r, g, b, alpha), (sz, sz), sz)
            screen.blit(particle_surf, (int(sx - sz), int(sy - sz)))
