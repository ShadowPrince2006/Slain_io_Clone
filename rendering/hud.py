import pygame


def draw(screen, player, current_zone_number, current_zone, zones):
    font = pygame.font.Font(None, 24)
    sfont = pygame.font.Font(None, 18)
    p = player

    level_txt = font.render(f"Level {p.level}", True, (255, 255, 255))
    screen.blit(level_txt, (10, 10))

    exp_pct = p.experience / max(p.experience_to_next, 1)
    bar_w, bar_h = 200, 14
    bar_x, bar_y = 10, 34
    pygame.draw.rect(screen, (40, 40, 40), (bar_x, bar_y, bar_w, bar_h), border_radius=3)
    if exp_pct > 0:
        pygame.draw.rect(screen, (100, 200, 255), (bar_x, bar_y, bar_w * exp_pct, bar_h), border_radius=3)
    exp_txt = sfont.render(f"EXP: {p.experience}/{p.experience_to_next}", True, (220, 220, 220))
    screen.blit(exp_txt, (bar_x + 4, bar_y + 1))

    hp_pct = p.health / max(p.max_health, 1)
    en_pct = p.energy / max(p.energy_pool, 1)

    hp_bar_y = bar_y + bar_h + 4
    pygame.draw.rect(screen, (40, 40, 40), (bar_x, hp_bar_y, bar_w, bar_h), border_radius=3)
    if hp_pct > 0:
        color = (220, 60, 60) if hp_pct > 0.3 else (255, 180, 40) if hp_pct > 0.15 else (255, 40, 40)
        pygame.draw.rect(screen, color, (bar_x, hp_bar_y, bar_w * hp_pct, bar_h), border_radius=3)
    hp_txt = sfont.render(f"HP: {int(p.health)}/{int(p.max_health)}", True, (220, 220, 220))
    screen.blit(hp_txt, (bar_x + 4, hp_bar_y + 1))

    en_bar_y = hp_bar_y + bar_h + 4
    pygame.draw.rect(screen, (40, 40, 40), (bar_x, en_bar_y, bar_w, bar_h), border_radius=3)
    if en_pct > 0:
        pygame.draw.rect(screen, (60, 100, 220), (bar_x, en_bar_y, bar_w * en_pct, bar_h), border_radius=3)
    en_txt = sfont.render(f"EN: {int(p.energy)}/{int(p.energy_pool)}", True, (220, 220, 220))
    screen.blit(en_txt, (bar_x + 4, en_bar_y + 1))

    zone_txt = sfont.render(f"Zone {current_zone_number}  SP: {p.skill_points}", True, (200, 200, 200))
    screen.blit(zone_txt, (10, en_bar_y + bar_h + 4))

    next_z = zones.get(current_zone_number + 1)
    if next_z and not current_zone.can_enter_next(p.level):
        req_txt = sfont.render(f"Next zone: lv {current_zone.next_zone_level} required",
                               True, (255, 180, 80))
        screen.blit(req_txt, (10, en_bar_y + bar_h + 22))
    elif p.level >= current_zone.max_level and next_z:
        capped_txt = sfont.render("Max level reached! Move to next zone",
                                  True, (255, 220, 80))
        screen.blit(capped_txt, (10, en_bar_y + bar_h + 22))
