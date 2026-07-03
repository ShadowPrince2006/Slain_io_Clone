from entities.zone import Zone


class World:
    def __init__(self):
        self.zones = {}
        for i in range(1, 4):
            Zone.get_or_create_zone(i, self.zones)
        self.current_zone_number = 1
        self.current_zone = self.zones[1]

    def ensure_zone_exists(self, zone_number):
        Zone.get_or_create_zone(zone_number, self.zones)

    def advance_zone(self):
        next_num = self.current_zone_number + 1
        self.ensure_zone_exists(next_num)
        self.current_zone_number = next_num
        self.current_zone = self.zones[self.current_zone_number]
        return self.current_zone.center()

    def can_enter_next(self, player_level):
        return self.current_zone.can_enter_next(player_level)

    def check_transition(self, player_x, player_level):
        zone = self.current_zone
        edge = zone.x + zone.width - 60
        if player_x > edge:
            if self.can_enter_next(player_level):
                cx, cy = self.advance_zone()
                return (cx, cy), None
            else:
                return None, edge
        return None, None
