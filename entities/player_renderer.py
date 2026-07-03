import math
import pygame
from settings import PLAYER_COLOR, ARM_BALL


def draw(player, screen, cam_x, cam_y, scale=1.0):
    mx, my = pygame.mouse.get_pos()
    world_mx = cam_x + mx / scale
    world_my = cam_y + my / scale
    player.mouse_world = (world_mx, world_my)
    sx = (player.x - cam_x) * scale
    sy = (player.y - cam_y) * scale
    r = int(player.radius * scale)

    dx = world_mx - player.x
    dy = world_my - player.y
    main_angle = math.atan2(dy, dx)

    if player.spawn_timer > 0:
        alpha = int(128 + 127 * math.sin(player.spawn_timer * 0.1))
        shield_surf = pygame.Surface((r * 4, r * 4), pygame.SRCALPHA)
        shield_radius = r + 8 + int(4 * math.sin(player.spawn_timer * 0.15))
        pygame.draw.circle(shield_surf, (255, 255, 255, alpha),
                           (r * 2, r * 2), shield_radius, 2)
        screen.blit(shield_surf, (sx - r * 2, sy - r * 2))

    now = pygame.time.get_ticks()
    for tx, ty, tr in player.swing_trail:
        tsx = (tx - cam_x) * scale
        tsy = (ty - cam_y) * scale
        trail_alpha = 80
        trail_surf = pygame.Surface((int(tr * scale * 2), int(tr * scale * 2)), pygame.SRCALPHA)
        pygame.draw.circle(trail_surf, (180, 180, 180, trail_alpha),
                           (int(tr * scale), int(tr * scale)), int(tr * scale))
        screen.blit(trail_surf, (int(tsx - tr * scale), int(tsy - tr * scale)))

    player.swing_trail = [(tx, ty, tr) for tx, ty, tr in player.swing_trail
                          if now % 5 != 0][-10:]

    angles = [main_angle - math.pi / 3, main_angle + math.pi / 3]
    for i, arm_angle in enumerate(angles):
        base_dist = (player.radius + player.arm_ball_radius + 3) * scale
        arc_effect = 0
        offset = 0

        if player.arm_attack and i == player.arm_side:
            arc_sign = 1 if i == 0 else -1
            arc_effect = arc_sign * math.radians(60) * player.arm_arc
            offset = player.arm_offset * scale

        final_angle = arm_angle + arc_effect
        ex = sx + (base_dist + offset) * math.cos(final_angle)
        ey = sy + (base_dist + offset) * math.sin(final_angle)

        pygame.draw.circle(screen, ARM_BALL, (int(ex), int(ey)), int(player.arm_ball_radius * scale))

    shadow_surf = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
    pygame.draw.circle(shadow_surf, (0, 0, 0, 60), (r, r), r)
    screen.blit(shadow_surf, (int(sx - r + 3 * scale), int(sy - r + 4 * scale)))

    pulse = 1 + 0.015 * math.sin(now * 0.003)
    pr = int(r * pulse)
    col = PLAYER_COLOR
    if player.is_blocking:
        col = (170, 200, 255)
    pygame.draw.circle(screen, col, (int(sx), int(sy)), pr)

    eye_dist = player.radius * 0.35 * scale
    eye_sep = player.radius * 0.3 * scale
    eye_radius = max(3, int(player.radius * 0.18 * scale))
    pupil_radius = max(1, eye_radius // 2)

    cos_a, sin_a = math.cos(main_angle), math.sin(main_angle)
    perp_cos, perp_sin = -sin_a, cos_a

    for side in (-1, 1):
        cx = sx + eye_dist * cos_a + side * eye_sep * perp_cos
        cy = sy + eye_dist * sin_a + side * eye_sep * perp_sin
        pygame.draw.circle(screen, (255, 255, 255), (int(cx), int(cy)), eye_radius)
        px = cx + pupil_radius * 0.5 * cos_a
        py = cy + pupil_radius * 0.5 * sin_a
        pygame.draw.circle(screen, (20, 20, 20), (int(px), int(py)), pupil_radius)

    if player.is_blocking:
        block_alpha = int(100 + 80 * math.sin(now * 0.005))
        shield_arc = pygame.Surface((r * 3, r * 3), pygame.SRCALPHA)
        pygame.draw.arc(shield_arc, (100, 180, 255, block_alpha),
                        (0, 0, r * 3, r * 3),
                        main_angle - 1.2, main_angle + 1.2, int(3 * scale))
        screen.blit(shield_arc, (sx - r * 1.5, sy - r * 1.5))

    bar_w = r * 2
    bar_h = 6
    bar_x = sx - r
    bar_y = sy - r - 14

    hp_ratio = player.health / player.max_health
    pygame.draw.rect(screen, (60, 60, 60), (bar_x, bar_y, bar_w, bar_h))
    hp_color = (200, 60, 60) if hp_ratio > 0.3 else (255, 180, 40) if hp_ratio > 0.15 else (255, 40, 40)
    pygame.draw.rect(screen, hp_color, (bar_x, bar_y, bar_w * hp_ratio, bar_h))

    en_ratio = player.energy / player.energy_pool
    pygame.draw.rect(screen, (60, 60, 60), (bar_x, bar_y + 8, bar_w, bar_h))
    pygame.draw.rect(screen, (60, 100, 200), (bar_x, bar_y + 8, bar_w * en_ratio, bar_h))
