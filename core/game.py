import asyncio
import pygame
from settings import FPS
from core.camera import Camera
from core.game_state import GameState
from core.input_handler import InputHandler
from ui import death_screen


class Game:
    def __init__(self, screen):
        self.screen = screen
        self.camera = Camera()
        self.state = None
        self.input_handler = InputHandler()
        self.confirm_quit = False

    async def run(self):
        self.state = GameState()
        clock = pygame.time.Clock()

        while self.state.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return True
                if self.confirm_quit:
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_ESCAPE:
                            self.confirm_quit = False
                        elif event.key == pygame.K_RETURN or event.key == pygame.K_y:
                            return True
                    elif event.type == pygame.MOUSEBUTTONDOWN:
                        mx, my = event.pos
                        w, h = self.screen.get_size()
                        yes_btn = pygame.Rect(w // 2 - 90, h // 2 + 30, 70, 36)
                        no_btn = pygame.Rect(w // 2 + 20, h // 2 + 30, 70, 36)
                        if yes_btn.collidepoint(mx, my):
                            return True
                        elif no_btn.collidepoint(mx, my):
                            self.confirm_quit = False
                else:
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                        self.confirm_quit = True
                    else:
                        self.input_handler.handle_event(event, self.state)

            if not self.confirm_quit:
                self.input_handler.handle_mouse_attack(self.state)
                keys = pygame.key.get_pressed()
                await self.state.update(keys)

            self.state.draw(self.screen, self.camera)
            if self.confirm_quit:
                self._draw_quit_overlay()

            pygame.display.flip()
            clock.tick(FPS)
            await asyncio.sleep(0)

        await death_screen.show(self.screen, self.state.death_stats, self.state.player)
        return True

    def _draw_quit_overlay(self):
        w, h = self.screen.get_size()
        overlay = pygame.Surface((w, h))
        overlay.set_alpha(160)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))

        font_l = pygame.font.Font(None, 40)
        font_s = pygame.font.Font(None, 24)
        t = font_l.render("Return to menu?", True, (255, 255, 255))
        tr = t.get_rect(center=(w // 2, h // 2 - 30))
        self.screen.blit(t, tr)

        t2 = font_s.render("Your progress in this run will be lost", True, (200, 200, 200))
        t2r = t2.get_rect(center=(w // 2, h // 2 + 5))
        self.screen.blit(t2, t2r)

        yes_btn = pygame.Rect(w // 2 - 90, h // 2 + 35, 70, 36)
        no_btn = pygame.Rect(w // 2 + 20, h // 2 + 35, 70, 36)
        mouse_pos = pygame.mouse.get_pos()

        for btn, label, col in [
            (yes_btn, "Yes", (180, 60, 60)),
            (no_btn, "No", (60, 100, 60)),
        ]:
            is_hover = btn.collidepoint(mouse_pos)
            c = (min(255, col[0] + 60), min(255, col[1] + 60), min(255, col[2] + 60)) if is_hover else col
            pygame.draw.rect(self.screen, c, btn, border_radius=6)
            pygame.draw.rect(self.screen, (200, 200, 200), btn, 1, border_radius=6)
            lt = font_s.render(label, True, (255, 255, 255))
            self.screen.blit(lt, lt.get_rect(center=btn.center))

        hint = font_s.render("ESC to cancel  •  Enter/Y to confirm", True, (150, 150, 150))
        hr = hint.get_rect(center=(w // 2, h // 2 + 85))
        self.screen.blit(hint, hr)
