# Slain.io 🎮

2D action game written in Python with Pygame. Fight waves of monsters, collect food, level up, upgrade skills, and survive through increasingly difficult zones.

## Controls

| Key | Action |
|-----|--------|
| WASD | Move |
| LMB (hold) | Attack |
| X / LMB (click on stat) | Block |
| 1–9 | Upgrade skill |
| ESC | Pause / Quit confirm |

## How to run

```bash
pip install pygame
python main.py
```

No virtual environment or package manager required — only dependency is `pygame`.

## Features

- 6 monster types: Crasher, Slasher, Snake, Berserker, Mage, Worm
- 3 skill categories with 14 upgradable attributes
- Zone-based progression (zones scale in size and difficulty)
- Combat mechanics: armor, penetration, blocking, damage reflection, life steal, crits
- Particle effects, minimap, stats panel

## Project structure

```
main.py              — entry point
config.py            — all game constants
core/                — game loop, state, input, camera, world
entities/            — player, bot, food, zone, hitbox, renderers
systems/             — bot AI, collision, food spawn, particles, text
combat/              — damage & XP formulas (no pygame dependency)
rendering/           — HUD, minimap, zone renderer, stats panel
ui/                  — menus, skill selection, death screen
old/                 — historical snapshots (not active)
```

## License

MIT
