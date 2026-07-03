import math
import random
from config import get_monsters_for_zone, BOT_RESPAWN_INTERVAL, BOT_BASE_COUNT, BOT_COUNT_PER_ZONE, BOT_MIN_COUNT, BOT_AGGRO_LIMIT
from entities.bot import Bot


class BotSystem:
    def __init__(self):
        self.bots = []
        self.respawn_timer = 0
        self.respawn_interval = BOT_RESPAWN_INTERVAL

    def spawn_for_zone(self, zone, zone_number):
        self.bots = []
        self.zone = zone
        self.zone_number = zone_number
        for _ in range(self._max_count()):
            self._spawn_one()
        self.respawn_timer = 0

    def _max_count(self):
        return max(BOT_MIN_COUNT, BOT_BASE_COUNT + (self.zone_number - 1) * BOT_COUNT_PER_ZONE)

    def _spawn_one(self):
        pool = get_monsters_for_zone(self.zone_number)
        t = random.choice(pool)
        margin = 100
        bx = random.randint(int(self.zone.x + margin), int(self.zone.x + self.zone.width - margin))
        by = random.randint(int(self.zone.y + margin), int(self.zone.y + self.zone.height - margin))
        zone_bounds = {"x": self.zone.x, "y": self.zone.y, "w": self.zone.width, "h": self.zone.height}
        self.bots.append(Bot(bx, by, self.zone_number, t, zone_bounds))

    async def update(self, player):
        self._check_respawn()
        if not self.bots:
            return
        for bot in self.bots[:]:
            bx = bot.x
            zone = self.zone
            if bx < zone.x - 200:
                bot.x = zone.x + 100
                bot.y = random.randint(int(zone.y + 50), int(zone.y + zone.height - 50))
            elif bx > zone.x + zone.width + 200:
                bot.x = zone.x + zone.width - 100
                bot.y = random.randint(int(zone.y + 50), int(zone.y + zone.height - 50))

        with_dist = [(math.hypot(player.x - b.x, player.y - b.y), b) for b in self.bots]
        with_dist.sort(key=lambda x: x[0])
        aggro_set = set(id(b) for _, b in with_dist[:BOT_AGGRO_LIMIT])
        for bot in self.bots[:]:
            bot.update(player, aggro=id(bot) in aggro_set)

    def _check_respawn(self):
        if len(self.bots) >= self._max_count():
            self.respawn_timer = 0
            return
        self.respawn_timer += 1
        if self.respawn_timer >= self.respawn_interval:
            self.respawn_timer = 0
            for _ in range(random.randint(1, 3)):
                if len(self.bots) < self._max_count():
                    self._spawn_one()

    def remove_bot(self, bot):
        if bot in self.bots:
            self.bots.remove(bot)
