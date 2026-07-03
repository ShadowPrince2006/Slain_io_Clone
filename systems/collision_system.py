from config import FOOD_XP_BASE, KILL_XP_BASE, XP_WEAK_MONSTER_PENALTY, STRONG_MONSTER_BONUS
from combat.damage_calculator import calculate_food_xp, calculate_kill_xp, calculate_player_attack


class CollisionSystem:
    def __init__(self):
        pass

    async def update(self, player, bot_system, food_system, particle_system, text_system, current_zone):
        self._check_food(player, food_system, particle_system, current_zone)
        self._check_bot_attacks(player, bot_system, text_system, particle_system)
        self._check_player_attack(player, bot_system, particle_system, text_system, current_zone)

    def _check_food(self, player, food_system, particle_system, current_zone):
        p_body = player.body_hitbox
        for food in food_system.food_list[:]:
            if p_body.collides_with(food.body_hitbox):
                exp = calculate_food_xp(current_zone.number, FOOD_XP_BASE)
                if getattr(food, "is_special", False):
                    exp = int(exp * food.xp_mult)
                    particle_system.emit(food.x, food.y, 10, (255, 215, 0),
                                         size_range=(4, 8), life=30, speed_range=(2, 4))
                else:
                    particle_system.emit(food.x, food.y, 6, food.color)
                if player.gain_experience(exp, current_zone):
                    particle_system.emit_level_up(food.x, food.y)
                food_system.remove_food(food)

    def _check_bot_attacks(self, player, bot_system, text_system, particle_system):
        p_body = player.body_hitbox
        for bot in bot_system.bots[:]:
            if bot.can_deal_damage():
                if p_body.collides_with(bot.body_hitbox):
                    raw_damage = bot.get_damage()
                    bot_armor_pen = bot.get_armor_penetration()
                    reflected, final_damage = player.take_damage(raw_damage, bot_armor_pen)
                    if final_damage > 0:
                        text_system.add(
                            player.x, player.y - player.radius,
                            str(int(final_damage)), (230, 0, 0),
                        )
                    if reflected > 0:
                        text_system.add(
                            bot.x, bot.y - bot.radius,
                            str(int(reflected)), (200, 200, 0),
                        )
                        bot.health -= reflected
                        particle_system.emit(bot.x, bot.y, 4, (200, 200, 0),
                                             size_range=(2, 4), life=15, speed_range=(1, 3))
                    if player.is_blocking and final_damage > 0:
                        particle_system.emit_impact(player.x, player.y, (100, 180, 255), size=5)
                    bot.cooldown = bot.max_cooldown

    def _check_player_attack(self, player, bot_system, particle_system, text_system, current_zone):
        fist = player.get_fist_hitbox()
        if fist is None:
            player.hit_bots.clear()
            return
        for bot in bot_system.bots[:]:
            if id(bot) in player.hit_bots:
                continue
            if not fist.collides_with(bot.body_hitbox):
                continue
            player.hit_bots.add(id(bot))
            damage, is_crit, healed = calculate_player_attack(player, bot.get_armor_penetration())
            bot.health -= damage
            if is_crit:
                text_system.add(bot.x, bot.y - bot.radius,
                                f"CRIT {int(damage)}", (255, 255, 50))
            else:
                text_system.add(bot.x, bot.y - bot.radius,
                                str(int(damage)), (255, 200, 50))
            if healed > 0:
                text_system.add(
                    player.x + 10, player.y - player.radius,
                    f"+{int(healed)}", (0, 165, 0),
                )
                player.health = min(player.max_health, player.health + healed)
            if is_crit:
                player.energy = min(player.energy_pool, player.energy + 2)
            self._handle_bot_death(bot, player, bot_system, particle_system, text_system, current_zone)

    def _handle_bot_death(self, bot, player, bot_system, particle_system, text_system, current_zone):
        if bot.health > 0:
            return
        if bot.monster_type == "Snake" and bot.segments:
            ns = bot.segments.pop(0)
            bot.x, bot.y = ns["x"], ns["y"]
            bot.radius = ns["radius"]
            bot.max_health = int(bot.max_health * 0.6)
            bot.health = bot.max_health
            return
        exp = calculate_kill_xp(KILL_XP_BASE, current_zone.number, bot.zone_number, player.level, XP_WEAK_MONSTER_PENALTY, STRONG_MONSTER_BONUS)
        if player.gain_experience(exp, current_zone):
            particle_system.emit_level_up(bot.x, bot.y)
        player.kills += 1
        death_colors = {
            "Crasher": (200, 60, 60),
            "Slasher": (60, 100, 200),
            "Snake": (160, 60, 200),
            "Berserker": (200, 40, 40),
            "Mage": (40, 40, 180),
            "Worm": (40, 180, 40),
        }
        color = death_colors.get(bot.monster_type, (200, 200, 200))
        particle_system.emit(bot.x, bot.y, 15, color, size_range=(3, 7), life=45, speed_range=(2, 6))
        bot_system.remove_bot(bot)
