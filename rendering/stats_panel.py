import pygame
from ui.skills_data import selected_skills, DISPLAY_NAMES
from config import ATTRIBUTE_FORMULAS
from entities.player import Player


class StatsPanel:
    def __init__(self):
        self.buttons = []

    def draw(self, screen, player):
        w, h = screen.get_size()
        self.buttons = []
        font = pygame.font.Font(None, 16)
        bfont = pygame.font.Font(None, 20)
        sfont = pygame.font.Font(None, 14)
        panel_w = 250
        sp = player
        mouse_pos = pygame.mouse.get_pos()

        cat_colors = {
            "Defence": (180, 180, 180),
            "Offence": (255, 150, 200),
            "Special": (255, 255, 180),
        }

        content_h = 30
        for cat in ["Defence", "Offence", "Special"]:
            content_h += 18 + len(selected_skills.get(cat, [])) * 20 + 6
        panel_h = content_h + 12
        px, py = 10, h - panel_h - 10

        pygame.draw.rect(screen, (25, 45, 30), (px, py, panel_w, panel_h), border_radius=8)
        pygame.draw.rect(screen, (200, 200, 200), (px, py, panel_w, panel_h), 1, border_radius=8)

        t = bfont.render(f"Stats (pts: {sp.skill_points})", True, (255, 255, 255))
        screen.blit(t, (px + 8, py + 6))

        y = py + 30
        for cat in ["Defence", "Offence", "Special"]:
            cat_txt = font.render(cat, True, cat_colors.get(cat, (200, 200, 200)))
            screen.blit(cat_txt, (px + 10, y))
            y += 18
            for attr_key in selected_skills.get(cat, []):
                name = DISPLAY_NAMES.get(attr_key, attr_key)
                val = getattr(sp, attr_key, 0)
                if isinstance(val, float):
                    display = f"  {name}: {val:.2f}"
                else:
                    display = f"  {name}: {val}"

                color = (220, 220, 220)
                txt = font.render(display, True, color)
                screen.blit(txt, (px + 10, y))

                if sp.skill_points > 0:
                    btn = pygame.Rect(px + panel_w - 32, y, 24, 18)
                    green = (60, 160, 60) if not btn.collidepoint(mouse_pos) else (100, 220, 100)
                    pygame.draw.rect(screen, green, btn, border_radius=4)
                    pygame.draw.rect(screen, (200, 255, 200), btn, 1, border_radius=4)
                    screen.blit(font.render("+", True, (255, 255, 255)), (btn.x + 7, btn.y - 1))
                    self.buttons.append((btn, "upgrade", attr_key))
                    if btn.collidepoint(mouse_pos):
                        fmt = ATTRIBUTE_FORMULAS.get(attr_key)
                        if fmt:
                            lv = sp.attribute_levels.get(attr_key, 0) + 1
                            val = Player.compute_value(fmt, lv)
                            cur = getattr(sp, fmt["target"], 0)
                            tip = f"{fmt['target']}: {cur:.1f} -> {val:.1f}"
                            tr = sfont.render(tip, True, (255, 255, 200))
                            screen.blit(tr, (px + panel_w + 5, y))

                y += 20
            y += 6

    def handle_click(self, pos, player):
        for btn, action, attr_key in self.buttons:
            if btn.collidepoint(pos):
                if action == "upgrade":
                    player.upgrade_skill(attr_key)
                return True
        return False
