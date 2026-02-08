# Nano Platformer (Python)

2D platformer built with `pygame` with:

- frame-based sprite animations
- 12-stage campaign loaded from JSON (normal + boss stages)
- world map + intermission shop progression loop
- combat (melee attacks), enemy HP, projectile enemies, boss patterns
- checkpoints and persistent progression save
- magenta background removal for Nano Banana Pro sprite outputs

It runs immediately with fallback art, and auto-loads custom sprites from `assets/sprites/`.

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 game.py
```

## Controls

Map:

- Move selection: `Up/Down` or `W/S`
- Start selected stage: `Enter` or `N`
- Continue highest unlocked stage: `C`
- Restart run from stage 1: `R`
- Wipe save progress: `X`

In stage:

- Move: `A/D` or arrow keys
- Jump: `Space`, `W`, or `Up`
- Attack: `J` or `F` or `K`
- Restart from stage 1: `R`
- Return to map: `M`

Shop:

- Buy upgrades: `1`..`5`
- Continue to next stage: `Enter` or `N`

## Sprite workflow (Nano Banana Pro)

1. Open `/Users/joy/Documents/Games 1/prompts/nano_banana_prompts.md`.
2. Generate frames exactly as named in `/Users/joy/Documents/Games 1/assets/sprites/README.md`.
3. Place all PNGs into `/Users/joy/Documents/Games 1/assets/sprites/`.

The game removes a magenta background (`#FF00FF`) at load time, so transparent backgrounds are not required.

## Notes

- If an asset file is missing, the game uses a placeholder sprite for that object.
- Levels are loaded from `/Users/joy/Documents/Games 1/levels/levels.json`.
- Save file is `/Users/joy/Documents/Games 1/savegame.json` and stores:
  - `unlocked_level`
  - `bank_coins`
  - `completed_levels`
  - `upgrades`
- Adaptive assist: after repeated deaths on a stage, enemy HP/projectile pressure scales down (shown as `Assist` in HUD).
- Background color keying can be tuned in `/Users/joy/Documents/Games 1/game.py` via:
  - `NANO_BG_COLOR`
  - `NANO_BG_TOLERANCE`
