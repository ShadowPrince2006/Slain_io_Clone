import math


class CircleHitbox:
    __slots__ = ("x", "y", "radius")

    def __init__(self, x=0, y=0, radius=0):
        self.x = x
        self.y = y
        self.radius = radius

    def collides_with(self, other):
        dx = self.x - other.x
        dy = self.y - other.y
        return math.hypot(dx, dy) < self.radius + other.radius
