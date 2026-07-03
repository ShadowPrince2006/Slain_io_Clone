import pygame
from settings import WHITE, GROUP_COLORS
from config import SKILL_CATEGORIES, DISPLAY_NAMES, ATTRIBUTE_FORMULAS
from ui.skills_data import selected_skills
from entities.player import Player


class SkillsMenu:
    def __init__(self, screen):
        self.screen = screen
        self.skill_slots = {}
        self.hovered = None
        self.back_button = None

    def draw(self):
        w, h = self.screen.get_size()
        panel_w = 800
        panel_h = 620
        px = (w - panel_w) // 2
        py = (h - panel_h) // 2
        self.hovered = None
        mouse_pos = pygame.mouse.get_pos()

        bg = pygame.Surface((w, h))
        for i in range(0, w, 40):
            pygame.draw.line(bg, (60, 70, 65), (i, 0), (i, h))
        for i in range(0, h, 40):
            pygame.draw.line(bg, (60, 70, 65), (0, i), (w, i))
        bg.set_alpha(80)
        self.screen.blit(bg, (0, 0))

        shadow = pygame.Surface((panel_w + 6, panel_h + 6))
        shadow.fill((0, 0, 0))
        shadow.set_alpha(50)
        self.screen.blit(shadow, (px + 3, py + 3))

        pygame.draw.rect(self.screen, (25, 30, 28), (px, py, panel_w, panel_h), border_radius=16)
        pygame.draw.rect(self.screen, (160, 170, 160), (px, py, panel_w, panel_h), 2, border_radius=16)

        tfont = pygame.font.Font(None, 40)
        t = tfont.render("⚔  Choose Your Skills  ⚔", True, (220, 220, 220))
        self.screen.blit(t, t.get_rect(center=(px + panel_w // 2, py + 32)))

        sfont = pygame.font.Font(None, 16)
        hint = sfont.render("Click a slot to cycle through available skills", True, (150, 160, 150))
        self.screen.blit(hint, hint.get_rect(center=(px + panel_w // 2, py + 58)))
        hint2 = sfont.render("Press ESC when done", True, (150, 160, 150))
        self.screen.blit(hint2, hint2.get_rect(center=(px + panel_w // 2, py + 74)))

        cat_x = px + 20
        cat_w = (panel_w - 60) // 3
        cat_y = py + 88
        cat_h = panel_h - 110
        self.skill_slots = {}

        cat_order = ["Defence", "Offence", "Special"]
        cat_icons = {"Defence": "🛡", "Offence": "⚔", "Special": "✨"}
        cat_descs = {"Defence": "Survivability", "Offence": "Damage", "Special": "Utility"}

        for ci, cat in enumerate(cat_order):
            cx = cat_x + ci * (cat_w + 10)
            gc = GROUP_COLORS.get(cat, (180, 180, 180))

            header_bg = pygame.Surface((cat_w, 36))
            header_bg.fill(gc)
            header_bg.set_alpha(30)
            self.screen.blit(header_bg, (cx, cat_y))

            icon = cat_icons.get(cat, "")
            hfont = pygame.font.Font(None, 26)
            ht = hfont.render(f"{icon} {cat}", True, gc)
            self.screen.blit(ht, ht.get_rect(midtop=(cx + cat_w // 2, cat_y + 4)))

            dfont = pygame.font.Font(None, 14)
            dt = dfont.render(cat_descs.get(cat, ""), True, (140, 150, 140))
            self.screen.blit(dt, dt.get_rect(midtop=(cx + cat_w // 2, cat_y + 30)))

            slot_y = cat_y + 56
            for i, attr in enumerate(selected_skills.get(cat, [])):
                rect = pygame.Rect(cx + 4, slot_y, cat_w - 8, 90)
                is_hover = rect.collidepoint(mouse_pos)

                slot_bg = (45, 55, 50) if not is_hover else (55, 70, 62)
                pygame.draw.rect(self.screen, slot_bg, rect, border_radius=8)
                border_c = gc if is_hover else (80, 90, 80)
                pygame.draw.rect(self.screen, border_c, rect, 1 if not is_hover else 2, border_radius=8)

                if is_hover:
                    self.hovered = (cat, i)
                    glow = pygame.Surface((rect.w + 4, rect.h + 4))
                    glow.fill(gc)
                    glow.set_alpha(20)
                    self.screen.blit(glow, (rect.x - 2, rect.y - 2))

                nfont = pygame.font.Font(None, 20)
                name = DISPLAY_NAMES.get(attr, attr)
                nt = nfont.render(name, True, (220, 230, 220))
                self.screen.blit(nt, nt.get_rect(midtop=(rect.centerx, rect.y + 6)))

                fmt = ATTRIBUTE_FORMULAS.get(attr)
                if fmt:
                    lv = 1
                    val = Player.compute_value(fmt, lv)
                    target_name = fmt["target"]
                    cur = getattr(Player(0, 0), target_name, 0)
                    vfont = pygame.font.Font(None, 14)
                    vt = vfont.render(f"Level {lv}: {val:.2f}", True, (160, 200, 160))
                    self.screen.blit(vt, vt.get_rect(midtop=(rect.centerx, rect.y + 28)))
                    if fmt["type"] == "linear":
                        vt2 = vfont.render(f"+{fmt['growth']}/lvl", True, (130, 150, 130))
                    else:
                        vt2 = vfont.render(f"diminishing returns", True, (130, 150, 130))
                    self.screen.blit(vt2, vt2.get_rect(midtop=(rect.centerx, rect.y + 46)))
                    meta = attr.replace("_", " ").title()
                    mt = vfont.render(meta, True, (120, 130, 120))
                    self.screen.blit(mt, mt.get_rect(midtop=(rect.centerx, rect.y + 64)))

                self.skill_slots[(cat, i)] = rect
                slot_y += 96

        self._draw_back_button(px, py, panel_w, mouse_pos)
        self._draw_legend(px, py, panel_w)

    def _draw_legend(self, px, py, panel_w):
        lfont = pygame.font.Font(None, 14)
        ly = py + 590
        colors = [
            ("Defence", GROUP_COLORS["Defence"]),
            ("Offence", GROUP_COLORS["Offence"]),
            ("Special", GROUP_COLORS["Special"]),
        ]
        x = px + 20
        for name, col in colors:
            pygame.draw.circle(self.screen, col, (x + 5, ly + 5), 4)
            t = lfont.render(name, True, col)
            self.screen.blit(t, (x + 14, ly))
            x += 100

    def _draw_back_button(self, px, py, panel_w, mouse_pos):
        bw, bh = 160, 36
        bx = px + panel_w // 2 - bw // 2
        by = py + 545
        self.back_button = pygame.Rect(bx, by, bw, bh)
        is_hover = self.back_button.collidepoint(mouse_pos)
        col = (70, 80, 70) if not is_hover else (90, 105, 90)
        pygame.draw.rect(self.screen, col, self.back_button, border_radius=8)
        pygame.draw.rect(self.screen, (160, 170, 160), self.back_button, 1, border_radius=8)
        bfont = pygame.font.Font(None, 22)
        bt = bfont.render("Back to Menu", True, (220, 220, 220))
        self.screen.blit(bt, bt.get_rect(center=self.back_button.center))

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.back_button and self.back_button.collidepoint(event.pos):
                return "back"
            for (cat, i), rect in self.skill_slots.items():
                if rect.collidepoint(event.pos):
                    self.cycle_skill(cat, i)
                    return True
        return False

    def cycle_skill(self, group, index):
        skills_in_group = SKILL_CATEGORIES[group]
        current = selected_skills[group][index]
        all_attrs = [attr for _, attr in skills_in_group]
        if len(all_attrs) <= 1:
            return
        taken = set(selected_skills[group][:index] + selected_skills[group][index + 1:])
        current_idx = all_attrs.index(current)
        for offset in range(1, len(all_attrs)):
            next_idx = (current_idx + offset) % len(all_attrs)
            candidate = all_attrs[next_idx]
            if candidate not in taken:
                selected_skills[group][index] = candidate
                return
