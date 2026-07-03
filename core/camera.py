class Camera:
    def __init__(self, base_scale=1.0, base_radius=20):
        self.base_scale = base_scale
        self.base_radius = base_radius
        self.x = 0
        self.y = 0

    def get_scale(self, player_radius):
        return self.base_scale * (self.base_radius / max(player_radius, 1))

    def get_position(self, player, screen_size, scale):
        w, h = screen_size
        tx = player.x - (w / 2) / scale
        ty = player.y - (h / 2) / scale
        self.x += (tx - self.x) * 0.08
        self.y += (ty - self.y) * 0.08
        return self.x, self.y
