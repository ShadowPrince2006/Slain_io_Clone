import pygame
from settings import get_zone_color


def draw(screen, current_zone, zones, bots, player):
    w, h = screen.get_size()
    map_w, map_h = 160, 120
    map_x, map_y = w - map_w - 15, 15

    map_rect = pygame.Rect(map_x, map_y, map_w, map_h)
    pygame.draw.rect(screen, (30, 30, 30), map_rect)
    pygame.draw.rect(screen, (200, 200, 200), map_rect, 1)

    oz_x, oz_y = current_zone.x, current_zone.y
    oz_w, oz_h = current_zone.width, current_zone.height
    mn_scale = map_h / oz_h * 0.9

    offset_x = map_x + (map_w - oz_w * mn_scale) / 2
    offset_y = map_y + (map_h - oz_h * mn_scale) / 2

    old_clip = screen.get_clip()
    screen.set_clip(map_rect)

    zone_color = get_zone_color(current_zone.number)
    pygame.draw.rect(screen, zone_color,
                     (offset_x, offset_y, oz_w * mn_scale, oz_h * mn_scale))

    prev_zone = zones.get(current_zone.number - 1)
    if prev_zone:
        px = offset_x + (prev_zone.x - oz_x) * mn_scale
        py = offset_y + (prev_zone.y - oz_y) * mn_scale
        pw = prev_zone.width * mn_scale
        ph = prev_zone.height * mn_scale
        pygame.draw.rect(screen, get_zone_color(prev_zone.number), (px, py, pw, ph))
        dark = pygame.Surface((pw, ph), pygame.SRCALPHA)
        dark.fill((0, 0, 0, 100))
        screen.blit(dark, (px, py))

    next_zone = zones.get(current_zone.number + 1)
    if next_zone:
        nx = offset_x + (next_zone.x - oz_x) * mn_scale
        ny = offset_y + (next_zone.y - oz_y) * mn_scale
        nw = next_zone.width * mn_scale
        nh = next_zone.height * mn_scale
        pygame.draw.rect(screen, get_zone_color(next_zone.number), (nx, ny, nw, nh))
        pygame.draw.rect(screen, (255, 255, 100), (nx, ny, nw, nh), 1)

    for bot in bots:
        bx = offset_x + (bot.x - oz_x) * mn_scale
        by = offset_y + (bot.y - oz_y) * mn_scale
        if map_rect.collidepoint(bx, by):
            pygame.draw.circle(screen, (255, 80, 80), (int(bx), int(by)), 2)

    px = offset_x + (player.x - oz_x) * mn_scale
    py = offset_y + (player.y - oz_y) * mn_scale
    pygame.draw.circle(screen, (100, 255, 100), (int(px), int(py)), 4)

    screen.set_clip(old_clip)
