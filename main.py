import sys
import asyncio
import pygame

from settings import WIDTH, HEIGHT, FPS
from core.game import Game
from ui.main_menu import MainMenu
from ui.skills_menu import SkillsMenu

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("Slain.io")


async def main():
    menu = MainMenu(screen)
    skills_menu = SkillsMenu(screen)
    in_skills = False
    clock = pygame.time.Clock() 

    while True:
        game = Game(screen)
        in_menu = True

        while in_menu:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif in_skills:
                    result = skills_menu.handle_event(event)
                    if result == "back":
                        in_skills = False
                    elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                        in_skills = False
                else:
                    result = menu.handle_event(event)
                    if result == "play":
                        in_menu = False
                        in_skills = False
                    elif result == "skills":
                        in_skills = True

            if in_skills:
                skills_menu.draw()
            else:
                menu.draw()

            pygame.display.flip()
            clock.tick(FPS)
            await asyncio.sleep(0)

        await game.run()


if __name__ == "__main__":
    asyncio.run(main())
