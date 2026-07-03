import pygame

from settings import GAME_BORDER
from ui.skills_data import selected_skills
from entities.player import Player
from systems.player_system import PlayerSystem
from systems.bot_system import BotSystem
from systems.food_system import FoodSystem
from systems.particle_system import ParticleSystem
from systems.text_system import TextSystem
from systems.collision_system import CollisionSystem
from core.world import World
from rendering import zone_renderer, hud, minimap
from rendering.stats_panel import StatsPanel
from entities import player_renderer, bot_renderer


class GameState:
    def __init__(self):
        self.world = World()

        cx, cy = self.world.current_zone.center()
        self.player = Player(cx, cy)
        self.player.apply_skills(selected_skills)

        self.player_system = PlayerSystem(self.player)
        self.bot_system = BotSystem()
        self.food_system = FoodSystem()
        self.particle_system = ParticleSystem()
        self.text_system = TextSystem()
        self.collision_system = CollisionSystem()

        self.bot_system.spawn_for_zone(self.world.current_zone, self.world.current_zone_number)

        self.stats_panel = StatsPanel()
        self.running = True
        self.death_stats = {}

    def advance_zone(self):
        cx, cy = self.world.advance_zone()
        self.player.x = cx
        self.player.y = cy
        self.bot_system.spawn_for_zone(self.world.current_zone, self.world.current_zone_number)

    async def update(self, keys):
        if not self.running:
            return

        import asyncio

        await asyncio.gather(
            self.player_system.update(keys, self.world.current_zone),
            self.bot_system.update(self.player),
            self.food_system.update(self.world.current_zone),
            self.particle_system.update(),
            self.text_system.update(),
        )

        await self.collision_system.update(
            self.player, self.bot_system, self.food_system,
            self.particle_system, self.text_system, self.world.current_zone,
        )

        self._check_zone_transition()
        self._check_death()

    def _check_zone_transition(self):
        result, edge = self.world.check_transition(self.player.x, self.player.level)
        if result is not None:
            self.advance_zone()
        elif edge is not None:
            self.player.x = edge

    def _check_death(self):
        if self.player.health <= 0:
            self.running = False
            self.death_stats = {
                "level": self.player.level,
                "zone": self.world.current_zone_number,
                "kills": self.player.kills,
            }

    def draw(self, screen, camera):
        w, h = screen.get_size()
        scale = camera.get_scale(self.player.radius)
        cam_x, cam_y = camera.get_position(self.player, (w, h), scale)

        self.world.ensure_zone_exists(self.world.current_zone_number + 1)
        screen.fill(GAME_BORDER)
        zone_renderer.draw_backgrounds(screen, cam_x, cam_y, scale,
                                       self.world.zones, self.world.current_zone, self.player.level)
        zone_renderer.draw_grid(screen, cam_x, cam_y, scale, self.world.current_zone)

        for food in self.food_system.food_list:
            food.draw(screen, cam_x, cam_y, scale)

        for bot in self.bot_system.bots:
            bot_renderer.draw(bot, screen, cam_x, cam_y, scale)

        player_renderer.draw(self.player, screen, cam_x, cam_y, scale)
        self.particle_system.draw(screen, cam_x, cam_y, scale)
        self.text_system.draw(screen, cam_x, cam_y, scale)
        hud.draw(screen, self.player, self.world.current_zone_number, self.world.current_zone, self.world.zones)
        self.stats_panel.draw(screen, self.player)
        minimap.draw(screen, self.world.current_zone, self.world.zones, self.bot_system.bots, self.player)

    def handle_stat_click(self, pos):
        return self.stats_panel.handle_click(pos, self.player)
