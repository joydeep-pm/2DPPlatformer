# Level format

The game loads `/Users/joy/Documents/Games 1/levels/levels.json`.

Top-level shape:

```json
{
  "levels": [ { "name": "Level Name", "...": "..." } ]
}
```

Per-level fields:

- `name`: string
- `kind`: `"normal"` or `"boss"`
- `clear_enemies`: bool (typically `true` on boss stages)
- `bonus_coins`: integer reward on stage clear
- `spawn`: `[x, y]`
- `solids`: array of `[x, y, width, height]`
- `coins`: array of `[x, y]`
- `checkpoints`: array of `[x, y, width, height]`
- `enemies`: array of objects:
  - `type`: `"walker"` or `"shooter"` or `"boss"`
  - `x`, `y`, `w`, `h`
  - `patrol_left`, `patrol_right`
  - `speed`
  - `hp`
  - `touch_damage`
  - `fire_interval` (shooter/boss)
  - `projectile_speed` (shooter/boss)
- `goal`: `[x, y, width, height]`
- `background`: optional sprite filename from `/Users/joy/Documents/Games 1/assets/sprites/`

Coordinates are pixels in a `960x540` play area.
