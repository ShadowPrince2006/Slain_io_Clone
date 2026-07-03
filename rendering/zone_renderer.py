import pygame
from settings import GAME_GRID, get_zone_color


def _zone_rect(zone, cam_x, cam_y, scale):
    return (
        int((zone.x - cam_x) * scale),
        int((zone.y - cam_y) * scale),
        int(zone.width * scale),
        int(zone.height * scale),
    )


def draw_backgrounds(screen, cam_x, cam_y, scale, zones, current_zone, player_level):
    zone = current_zone
    cur_bg = get_zone_color(zone.number)
    rect = _zone_rect(zone, cam_x, cam_y, scale)
    pygame.draw.rect(screen, cur_bg, rect)

    edge_x = int((zone.x + zone.width - 60 - cam_x) * scale)
    if 0 <= edge_x <= screen.get_width():
        pygame.draw.line(screen, (255, 100, 100), (edge_x, 0), (edge_x, screen.get_height()), max(2, int(2 * scale)))

    prev_zone = zones.get(zone.number - 1)
    if prev_zone:
        prev_bg = get_zone_color(prev_zone.number)
        pr = _zone_rect(prev_zone, cam_x, cam_y, scale)
        dark = pygame.Surface((pr[2], pr[3]), pygame.SRCALPHA)
        dark.fill((0, 0, 0, 100))
        pygame.draw.rect(screen, prev_bg, pr)
        screen.blit(dark, (pr[0], pr[1]))

    next_zone = zones.get(zone.number + 1)
    if next_zone:
        next_bg = get_zone_color(next_zone.number)
        nr = _zone_rect(next_zone, cam_x, cam_y, scale)
        pygame.draw.rect(screen, next_bg, nr)
        can_enter = zone.can_enter_next(player_level)
        border_color = (255, 255, 100) if not can_enter else (180, 255, 180)
        pygame.draw.rect(screen, border_color, nr, max(2, int(2 * scale)))
        if not can_enter:
            font = pygame.font.Font(None, 18)
            req_text = font.render(f"Requires lv {zone.next_zone_level}", True, (255, 255, 200))
            tx = nr[0] + nr[2] // 2 - req_text.get_width() // 2
            ty = nr[1] + nr[3] // 2 - req_text.get_height() // 2
            screen.blit(req_text, (tx, ty))


def draw_grid(screen, cam_x, cam_y, scale, current_zone=None):
    if current_zone is None:
        return
    w, h = screen.get_size()
    gs = 80 * scale
    sx = -((cam_x * scale) % gs)
    sy = -((cam_y * scale) % gs)
    if gs < 4:
        return
    zone_rect = pygame.Rect(_zone_rect(current_zone, cam_x, cam_y, scale))
    old_clip = screen.get_clip()
    screen.set_clip(zone_rect)
    for x in range(int(sx), w, int(gs)):
        pygame.draw.line(screen, GAME_GRID, (x, 0), (x, h))
    for y in range(int(sy), h, int(gs)):
        pygame.draw.line(screen, GAME_GRID, (0, y), (w, y))
    screen.set_clip(old_clip)
