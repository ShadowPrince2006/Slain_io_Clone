import sys
import pygame


class InputHandler:
    def __init__(self):
        self.kb_block = False
        self.mb_block = False
        self._prev_lmb = False

    def handle_event(self, event, state):
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 3 and not self.kb_block:
                state.player.is_blocking = True
                self.mb_block = True
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 3:
                self.mb_block = False
                if not self.kb_block:
                    state.player.is_blocking = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_x and not self.mb_block:
                state.player.is_blocking = True
                self.kb_block = True
            elif event.key == pygame.K_j:
                state.player.level_up()
            elif pygame.K_1 <= event.key <= pygame.K_9:
                idx = event.key - pygame.K_1
                _upgrade_skill_slot(state.player, idx)
        elif event.type == pygame.KEYUP:
            if event.key == pygame.K_x:
                self.kb_block = False
                if not self.mb_block:
                    state.player.is_blocking = False

    def handle_mouse_attack(self, state):
        mouse_buttons = pygame.mouse.get_pressed()
        lmb = mouse_buttons[0]
        if lmb:
            if not self._prev_lmb:
                mx, my = pygame.mouse.get_pos()
                if state.handle_stat_click((mx, my)):
                    self._prev_lmb = lmb
                    return
            state.player.start_attack()
        self._prev_lmb = lmb


def _upgrade_skill_slot(player, idx):
    from ui.skills_data import selected_skills
    slot = 0
    for cat in ["Defence", "Offence", "Special"]:
        for attr_key in selected_skills.get(cat, []):
            if slot == idx:
                player.upgrade_skill(attr_key)
                return
            slot += 1
