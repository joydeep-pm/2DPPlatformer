# Sprite drop folder

The game supports single-frame files and frame sequences.

## Static assets

- `tile_grass.png`
- `background_level1.png` ... `background_level12.png` (optional)

## Frame-sequence assets

Use contiguous numbering from `0`:

- Player:
  - `player_idle_0.png`, `player_idle_1.png`, ...
  - `player_run_0.png`, `player_run_1.png`, ...
  - `player_jump_0.png`, ...
  - `player_fall_0.png`, ...
  - `player_hurt_0.png`, ...
  - `player_attack_0.png`, `player_attack_1.png`, ...
- Enemy:
  - `enemy_slime_move_0.png`, `enemy_slime_move_1.png`, ...
  - optional fallback naming: `enemy_slime_idle_0.png`, ...
  - `enemy_shooter_idle_0.png`, `enemy_shooter_idle_1.png`, ...
  - `enemy_boss_idle_0.png`, `enemy_boss_idle_1.png`, ...
- Coin:
  - `coin_spin_0.png`, `coin_spin_1.png`, ...
- Goal flag:
  - `goal_flag_wave_0.png`, `goal_flag_wave_1.png`, ...
- Projectile:
  - `projectile_enemy.png`
  - `projectile_boss.png`

Legacy single-frame names still work:

- `player.png`, `enemy_slime.png`, `coin.png`, `goal_flag.png`

## Required generation constraints

- Background must be solid magenta: `#FF00FF` for non-background assets
- No text, no watermark, no logos
- Single subject centered in frame
- Pixel art style, clean silhouette, no blur
- Keep all important pixels inside canvas with margin

The game removes the magenta background color at runtime.
