import math
import pygame


def draw_eyes(screen, cx, cy, rad, angle, sz=1.0):
    ed = rad * 0.3 * sz
    es = rad * 0.25 * sz
    er = max(2.5, rad * 0.16 * sz)
    pr = max(1, er * 0.5)
    ca, sa = math.cos(angle), math.sin(angle)
    pc, ps = -sa, ca
    for side in (-1, 1):
        ex = cx + ed * ca + side * es * pc
        ey = cy + ed * sa + side * es * ps
        pygame.draw.circle(screen, (255, 255, 255), (int(ex), int(ey)), int(er))
        pygame.draw.circle(screen, (20, 20, 20), (int(ex + pr * 0.5 * ca), int(ey + pr * 0.5 * sa)), int(pr))


def draw(bot, screen, cam_x, cam_y, scale=1.0):
    sx = (bot.x - cam_x) * scale
    sy = (bot.y - cam_y) * scale
    r = int(bot.radius * scale)

    shadow_surf = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
    pygame.draw.circle(shadow_surf, (0, 0, 0, 50), (r, r), r)
    screen.blit(shadow_surf, (int(sx - r + 2 * scale), int(sy - r + 3 * scale)))

    if bot.elite_glow:
        glow_surf = pygame.Surface((r * 4, r * 4), pygame.SRCALPHA)
        glow_radius = int(r * 1.5)
        glow_alpha = int(30 + 20 * math.sin(pygame.time.get_ticks() * 0.003))
        glow_color = (*bot.base_color, glow_alpha)
        pygame.draw.circle(glow_surf, glow_color, (r * 2, r * 2), glow_radius)
        screen.blit(glow_surf, (int(sx - r * 2), int(sy - r * 2)))

    if bot.monster_type == "Crasher":
        if bot.is_charging:
            blink = (bot.blink_toggle // 4) % 2 == 0
            color = (255, 255, 200) if blink else bot.base_color
        elif bot.is_dashing:
            color = (255, 200, 100)
        else:
            color = bot.base_color
    else:
        color = bot.color

    if bot.monster_type == "Crasher" or bot.monster_type == "Berserker":
        spike_count = 10 if bot.monster_type == "Berserker" else 8
        for i in range(spike_count):
            angle = (2 * math.pi / spike_count) * i
            spike_len = r * 1.4 if bot.monster_type == "Berserker" else r * 1.3
            sx2 = sx + spike_len * math.cos(angle)
            sy2 = sy + spike_len * math.sin(angle)
            spike_color = (220, 40, 40) if bot.monster_type == "Berserker" else (180, 40, 40)
            pygame.draw.line(screen, spike_color, (sx, sy), (sx2, sy2), max(2, int(2 * scale)))
        if bot.is_dashing:
            trail_surf = pygame.Surface((r * 6, r * 6), pygame.SRCALPHA)
            pygame.draw.circle(trail_surf, (255, 200, 100, 60), (r * 3, r * 3), r * 2)
            screen.blit(trail_surf, (int(sx - r * 3), int(sy - r * 3)))
        pygame.draw.circle(screen, color, (int(sx), int(sy)), r)
        inner_r = int(r * 0.5)
        draw_eyes(screen, sx, sy, r, bot.look_angle)
        pygame.draw.circle(screen, (180, 40, 40), (int(sx), int(sy)), inner_r)

    elif bot.monster_type == "Slasher":
        la = bot.look_angle
        fist_r = max(2, int(bot.radius * 0.32 * scale))
        base_dist = (bot.radius + bot.radius * 0.32 + 3) * scale
        angles = [la - math.pi / 3, la + math.pi / 3]
        for i, arm_angle in enumerate(angles):
            arc_effect = 0
            offset = 0
            if bot.arm_attack and i == bot.arm_side:
                arc_sign = 1 if i == 0 else -1
                arc_effect = arc_sign * math.radians(60) * bot.arm_arc
                offset = bot.arm_offset * scale
            final_angle = arm_angle + arc_effect
            fx = sx + (base_dist + offset) * math.cos(final_angle)
            fy = sy + (base_dist + offset) * math.sin(final_angle)
            pygame.draw.circle(screen, (40, 60, 160), (int(fx), int(fy)), fist_r)
            pygame.draw.circle(screen, (60, 100, 200), (int(fx), int(fy)), fist_r, 1)
        pygame.draw.circle(screen, color, (int(sx), int(sy)), r)
        draw_eyes(screen, sx, sy, r, la)

    elif bot.monster_type == "Snake" or bot.monster_type == "Worm":
        for seg in bot.segments:
            seg_r = int(seg["radius"] * scale)
            seg_sx = (seg["x"] - cam_x) * scale
            seg_sy = (seg["y"] - cam_y) * scale
            col_seg = (140, 50, 180) if bot.monster_type == "Snake" else (40, 180, 40)
            pygame.draw.circle(screen, col_seg, (int(seg_sx), int(seg_sy)), seg_r)
            pygame.draw.circle(screen, (100, 30, 140) if bot.monster_type == "Snake" else (30, 140, 30),
                               (int(seg_sx), int(seg_sy)), seg_r, 1)
        pygame.draw.circle(screen, color, (int(sx), int(sy)), r)
        draw_eyes(screen, sx, sy, r, bot.look_angle)

    elif bot.monster_type == "Mage":
        pygame.draw.circle(screen, color, (int(sx), int(sy)), r)
        draw_eyes(screen, sx, sy, r, bot.look_angle)
        aura_r = int(r * 1.3)
        aura_surf = pygame.Surface((aura_r * 2, aura_r * 2), pygame.SRCALPHA)
        aura_alpha = int(40 + 30 * math.sin(pygame.time.get_ticks() * 0.005))
        pygame.draw.circle(aura_surf, (40, 40, 180, aura_alpha), (aura_r, aura_r), aura_r, 2)
        screen.blit(aura_surf, (int(sx - aura_r), int(sy - aura_r)))

    bar_w = r * 2
    bar_h = 4
    bar_x = sx - r
    bar_y = sy - r - 10
    hp_ratio = bot.health / bot.max_health
    pygame.draw.rect(screen, (60, 60, 60), (bar_x, bar_y, bar_w, bar_h))
    hp_color = (200, 60, 60) if hp_ratio > 0.3 else (255, 180, 40) if hp_ratio > 0.15 else (255, 40, 40)
    pygame.draw.rect(screen, hp_color, (bar_x, bar_y, bar_w * hp_ratio, bar_h))

    if bot.monster_type not in ("Crasher", "Berserker", "Slasher"):
        la = bot.look_angle
        fist_r = max(2, int(bot.radius * 0.32 * scale))
        base_dist = (bot.radius + fist_r / scale + 3) * scale
        angles = [la - math.pi / 3, la + math.pi / 3]
        for i, arm_angle in enumerate(angles):
            arc_effect = 0
            offset = 0
            if bot.arm_attack and i == bot.arm_side:
                arc_sign = 1 if i == 0 else -1
                arc_effect = arc_sign * math.radians(60) * bot.arm_arc
                offset = bot.arm_offset * scale
            final_angle = arm_angle + arc_effect
            fx = sx + (base_dist + offset) * math.cos(final_angle)
            fy = sy + (base_dist + offset) * math.sin(final_angle)
            pygame.draw.circle(screen, (180, 80, 60), (int(fx), int(fy)), fist_r)
            pygame.draw.circle(screen, (200, 120, 80), (int(fx), int(fy)), fist_r, 1)
