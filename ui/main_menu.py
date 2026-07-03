import pygame
from settings import (
    MENU_BG, MENU_BORDER, MENU_GRID, GRID_SIZE,
    WHITE, TEXT_BLACK, TEXT_GRAY, BTN_PLAY, BTN_SKILLS,
)


class MainMenu:
    def __init__(self, screen):
        self.screen = screen
        self.nickname = ""
        self.active = False
        self.input_rect = pygame.Rect(0, 0, 260, 32)
        self.grid_ox = 0
        self.grid_oy = 0
        self.play_btn = pygame.Rect(0, 0, 130, 36)
        self.sk_btn = pygame.Rect(0, 0, 130, 36)
        self.how_to_btn = pygame.Rect(0, 0, 130, 36)
        self.show_how_to = False

    def draw(self):
        w, h = self.screen.get_size()
        self.grid_ox += 0.5
        self.grid_oy += 0.5
        self.screen.fill(MENU_BG)

        gs = GRID_SIZE
        for x in range(int(self.grid_ox % gs), w, gs):
            pygame.draw.line(self.screen, MENU_GRID, (x, 0), (x, h))
        for y in range(int(self.grid_oy % gs), h, gs):
            pygame.draw.line(self.screen, MENU_GRID, (0, y), (w, y))

        if self.show_how_to:
            self._draw_how_to(w, h)
            return

        mw, mh = 340, 360
        mx, my = (w - mw) // 2, (h - mh) // 2

        shadow = pygame.Rect(mx + 4, my + 4, mw, mh)
        pygame.draw.rect(self.screen, (60, 80, 65), shadow, border_radius=15)
        pygame.draw.rect(self.screen, WHITE, (mx, my, mw, mh), border_radius=15)
        pygame.draw.rect(self.screen, MENU_BORDER, (mx, my, mw, mh), 3, border_radius=15)

        font_t = pygame.font.Font(None, 44)
        t = font_t.render("Slain.io", True, TEXT_BLACK)
        self.screen.blit(t, t.get_rect(center=(mx + mw // 2, my + 35)))

        font_n = pygame.font.Font(None, 20)
        self.input_rect.x = mx + 40
        self.input_rect.y = my + 70
        self.input_rect.w = 260

        pygame.draw.rect(self.screen, (240, 240, 240), self.input_rect, border_radius=6)
        pygame.draw.rect(self.screen, MENU_BORDER, self.input_rect, 2, border_radius=6)

        if self.nickname or self.active:
            ns = font_n.render(self.nickname, True, TEXT_BLACK)
        else:
            ns = font_n.render("Nickname", True, TEXT_GRAY)
        self.screen.blit(ns, (self.input_rect.x + 8, self.input_rect.y + 5))

        bfont = pygame.font.Font(None, 22)
        play_btn = pygame.Rect(mx + 20, my + 120, 140, 36)
        sk_btn = pygame.Rect(mx + 180, my + 120, 140, 36)

        pt = bfont.render("Play", True, WHITE)
        pygame.draw.rect(self.screen, BTN_PLAY, play_btn, border_radius=8)
        pygame.draw.rect(self.screen, (80, 200, 80), play_btn, 2, border_radius=8)
        self.screen.blit(pt, pt.get_rect(center=play_btn.center))

        st = bfont.render("Skills", True, WHITE)
        pygame.draw.rect(self.screen, BTN_SKILLS, sk_btn, border_radius=8)
        pygame.draw.rect(self.screen, (80, 120, 200), sk_btn, 2, border_radius=8)
        self.screen.blit(st, st.get_rect(center=sk_btn.center))

        cfont = pygame.font.Font(None, 22)
        ct = cfont.render("Controls", True, TEXT_BLACK)
        self.screen.blit(ct, ct.get_rect(center=(mx + mw // 2, my + 180)))

        instructions = [
            ("Move:", "WASD"),
            ("Attack:", "Left mouse button"),
            ("Block:", "Right mouse button / X"),
            ("Upgrade:", "Click + or keys 1-9"),
        ]
        af = pygame.font.Font(None, 18)
        nf = pygame.font.Font(None, 18)
        for i, (action, keys) in enumerate(instructions):
            at = af.render(action, True, TEXT_BLACK)
            self.screen.blit(at, (mx + 30, my + 200 + i * 26))
            kt = nf.render(keys, True, TEXT_BLACK)
            self.screen.blit(kt, (mx + 130, my + 200 + i * 26))

        how_to_btn = pygame.Rect(mx + 80, my + 315, 180, 30)
        pygame.draw.rect(self.screen, (80, 80, 80), how_to_btn, border_radius=6)
        how_to_t = bfont.render("How to Play", True, WHITE)
        self.screen.blit(how_to_t, how_to_t.get_rect(center=how_to_btn.center))
        self.how_to_btn = how_to_btn

        self.play_btn = play_btn
        self.sk_btn = sk_btn
        self.input_rect.h = 32

    def _draw_how_to(self, w, h):
        mx, my = 60, 40
        pw, ph = w - 120, h - 80

        pygame.draw.rect(self.screen, (30, 40, 35), (mx, my, pw, ph), border_radius=12)
        pygame.draw.rect(self.screen, (200, 200, 200), (mx, my, pw, ph), 2, border_radius=12)

        font_t = pygame.font.Font(None, 36)
        t = font_t.render("How to Play", True, (255, 255, 255))
        self.screen.blit(t, (mx + 20, my + 15))

        font_h = pygame.font.Font(None, 20)
        font_b = pygame.font.Font(None, 18)
        lines = [
            ("OBJECTIVE", (255, 220, 100)),
            ("Grow stronger by defeating monsters and collecting XP gems.", (200, 200, 200)),
            ("Enter new zones to face tougher challenges.", (200, 200, 200)),
            ("", None),
            ("CONTROLS", (255, 220, 100)),
            ("Move: WASD keys", (200, 200, 200)),
            ("Attack: Left mouse button", (200, 200, 200)),
            ("Block: Right mouse button or X key", (200, 200, 200)),
            ("Upgrade skills: Click + or press 1-9", (200, 200, 200)),
            ("", None),
            ("ATTRIBUTES", (255, 220, 100)),
            ("Defence: Max HP, Armor, HP Regen, Blocking", (200, 200, 200)),
            ("Offence: Attack DMG, Armor Pen, Attack SPD, Crit", (200, 200, 200)),
            ("Special: Move SPD, Energy, Life Steal, Reflection", (200, 200, 200)),
            ("", None),
            ("TIPS", (255, 220, 100)),
            ("Block reduces damage by up to 50%.", (200, 200, 200)),
            ("Energy regenerates while not attacking.", (200, 200, 200)),
            ("The map is infinite - keep moving right!", (200, 200, 200)),
            ("Stronger monsters drop more XP.", (200, 200, 200)),
        ]

        y = my + 60
        for text, color in lines:
            if not text:
                y += 6
                continue
            f = font_b if color != (255, 220, 100) else font_h
            r = f.render(text, True, color)
            self.screen.blit(r, (mx + 25, y))
            y += 22

        back_btn = pygame.Rect(mx + pw - 130, my + 15, 100, 30)
        pygame.draw.rect(self.screen, (150, 60, 60), back_btn, border_radius=6)
        back_t = font_h.render("Back", True, WHITE)
        self.screen.blit(back_t, back_t.get_rect(center=back_btn.center))
        self.how_to_btn = back_btn

    def _get_buttons(self):
        w, h = self.screen.get_size()
        mx, my = (w - 340) // 2, (h - 360) // 2
        return (
            pygame.Rect(mx + 20, my + 120, 140, 36),
            pygame.Rect(mx + 180, my + 120, 140, 36),
            pygame.Rect(mx + 80, my + 315, 180, 30),
        )

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.show_how_to:
                if self.how_to_btn.collidepoint(event.pos):
                    self.show_how_to = False
                return None

            if self.input_rect.collidepoint(event.pos):
                self.active = True
            else:
                self.active = False

            play_btn, sk_btn, how_btn = self._get_buttons()
            if play_btn.collidepoint(event.pos):
                return "play"
            elif sk_btn.collidepoint(event.pos):
                return "skills"
            elif how_btn.collidepoint(event.pos):
                self.show_how_to = True

        elif event.type == pygame.KEYDOWN and self.active and not self.show_how_to:
            if event.key == pygame.K_BACKSPACE:
                self.nickname = self.nickname[:-1]
            elif len(self.nickname) < 20:
                self.nickname += event.unicode

        return None
