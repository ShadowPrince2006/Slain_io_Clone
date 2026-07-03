import random
from config import FOOD_SPAWN_INTERVAL, FOOD_MAX_COUNT
from entities.food import Food


class FoodSystem:
    def __init__(self):
        self.food_list = []
        self.food_timer = 0

    async def update(self, current_zone):
        self.food_timer += 1
        if self.food_timer >= FOOD_SPAWN_INTERVAL and len(self.food_list) < FOOD_MAX_COUNT:
            self.food_timer = 0
            zone = current_zone
            x = random.randint(int(zone.x), int(zone.x + zone.width))
            y = random.randint(int(zone.y), int(zone.y + zone.height))
            self.food_list.append(Food(x, y))

    def remove_food(self, food):
        if food in self.food_list:
            self.food_list.remove(food)
