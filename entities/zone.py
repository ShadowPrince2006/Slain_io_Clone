import math
from config import ZONE_START_SIZE, ZONE_SIZE_INCREMENT, ZONE_LEVEL_MULTIPLIER, ZONE_NEXT_LEVEL_OFFSET, ZONE_BASE_LEVEL_REQ


class Zone:
    def __init__(self, number):
        self.number = number
        n = number - 1
        self.width = ZONE_START_SIZE[0] + n * ZONE_SIZE_INCREMENT
        self.height = ZONE_START_SIZE[1] + n * ZONE_SIZE_INCREMENT
        self.x = n * ZONE_START_SIZE[0] + ZONE_SIZE_INCREMENT * n * (n - 1) // 2
        height_difference = n * ZONE_SIZE_INCREMENT
        self.y = -height_difference // 2
        self.max_level = int(ZONE_LEVEL_MULTIPLIER * number)
        self.next_zone_level = max(ZONE_BASE_LEVEL_REQ, int(self.max_level - ZONE_NEXT_LEVEL_OFFSET))

    def contains(self, px, py):
        return self.x <= px <= self.x + self.width and self.y <= py <= self.y + self.height

    def can_enter_next(self, player_level):
        return player_level >= self.next_zone_level

    def center(self):
        return self.x + self.width // 2, self.y + self.height // 2

    @staticmethod
    def zone_number_at(x):
        if x < 0:
            return 1
        a = ZONE_SIZE_INCREMENT / 2
        b = ZONE_START_SIZE[0] - ZONE_SIZE_INCREMENT / 2
        c = -x
        disc = b * b - 4 * a * c
        if disc < 0:
            return 1
        n = int((-b + math.sqrt(disc)) / (2 * a)) + 1
        return max(1, n)

    @staticmethod
    def get_or_create_zone(number, zone_cache):
        if number not in zone_cache:
            zone_cache[number] = Zone(number)
        return zone_cache[number]

    def __repr__(self):
        return f"Zone({self.number}, x={self.x}, w={self.width}, max_lvl={self.max_level})"
