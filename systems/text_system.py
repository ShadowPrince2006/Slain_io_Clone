import pygame


class TextSystem:
    def __init__(self):
        self.floating_texts = []

    def add(self, x, y, text, color, alpha=255):
        self.floating_texts.append({
            "x": x, "y": y,
            "text": str(text),
            "color": color,
            "alpha": alpha,
        })

    async def update(self):
        for ft in self.floating_texts[:]:
            ft["y"] -= 1.5
            ft["alpha"] -= 4
            if ft["alpha"] <= 0:
                self.floating_texts.remove(ft)

    def draw(self, screen, cam_x, cam_y, scale):
        font = pygame.font.Font(None, 16)
        for ft in self.floating_texts:
            sx = (ft["x"] - cam_x) * scale
            sy = (ft["y"] - cam_y) * scale
            text = font.render(ft["text"], True, ft["color"])
            text.set_alpha(max(0, ft["alpha"]))
            r = text.get_rect(center=(int(sx), int(sy)))
            screen.blit(text, r)
