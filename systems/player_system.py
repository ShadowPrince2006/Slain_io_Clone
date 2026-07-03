class PlayerSystem:
    def __init__(self, player):
        self.player = player

    async def update(self, keys, current_zone):
        p = self.player
        map_w = current_zone.x + current_zone.width
        map_h = current_zone.y + current_zone.height
        p.move(keys, map_w, map_h)
        p.x = max(current_zone.x + p.radius, min(p.x, current_zone.x + current_zone.width - p.radius))
        p.y = max(current_zone.y + p.radius, min(p.y, current_zone.y + current_zone.height - p.radius))
        p.update_attack()
        p.update_energy()
        p.update_regen()
