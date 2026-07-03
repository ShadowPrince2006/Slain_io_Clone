import sys
import asyncio
import pygame


async def show(screen, death_stats, player):
    font_l = pygame.font.Font(None, 52)
    font_m = pygame.font.Font(None, 30)
    font_s = pygame.font.Font(None, 20)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1 and cont_btn.collidepoint(event.pos):
                    return

        w, h = screen.get_size()
        screen.fill((15, 10, 20))

        overlay = pygame.Surface((w, h))
        overlay.set_alpha(40)
        overlay.fill((200, 50, 50))
        screen.blit(overlay, (0, 0))

        t1 = font_l.render("YOU HAVE BEEN SLAIN", True, (220, 60, 60))
        r1 = t1.get_rect(center=(w // 2, h // 2 - 90))
        screen.blit(t1, r1)

        stats_lines = [
            f"Level: {death_stats.get('level', player.level)}",
            f"Zone: {death_stats.get('zone', 1)}",
            f"Kills: {death_stats.get('kills', player.kills)}",
            f"Score: {player.experience} EXP",
        ]
        for i, line in enumerate(stats_lines):
            t = font_m.render(line, True, (200, 200, 200))
            r = t.get_rect(center=(w // 2, h // 2 - 20 + i * 28))
            screen.blit(t, r)

        cont_btn = pygame.Rect(w // 2 - 80, h // 2 + 90, 160, 42)
        pygame.draw.rect(screen, (63, 171, 59), cont_btn, border_radius=8)
        pygame.draw.rect(screen, (100, 220, 100), cont_btn, 2, border_radius=8)
        t3 = font_s.render("Continue", True, (255, 255, 255))
        r3 = t3.get_rect(center=cont_btn.center)
        screen.blit(t3, r3)

        pygame.display.flip()
        await asyncio.sleep(0)
