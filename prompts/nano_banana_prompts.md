# Nano Banana Pro prompt pack (animation-ready)

Use one prompt per image and export each result as a PNG.

## Global constraints to repeat in every sprite prompt

- "2D side-view platformer sprite, pixel art, crisp edges, no blur."
- "Solid flat magenta background #FF00FF and no gradients in background."
- "No text, no watermark, no logo, no UI elements."
- "Subject centered and fully visible with 8% padding."
- "Keep proportions and colors consistent with previous frames in this animation set."

## 1) Player animation set

Canvas for all player frames: `160x224`  
Naming:

- `player_idle_0.png`, `player_idle_1.png`
- `player_run_0.png`, `player_run_1.png`, `player_run_2.png`, `player_run_3.png`
- `player_jump_0.png`
- `player_fall_0.png`
- `player_hurt_0.png`
- `player_attack_0.png`, `player_attack_1.png`

Base prompt text:
"2D side-view platformer hero sprite, facing right, cartoon explorer, blue tunic, dark boots, short brown hair, clean readable silhouette, 4-color shading per material, pixel art."

Frame-specific suffixes:

- Idle frame 0: "neutral standing pose, slight relaxed stance."
- Idle frame 1: "same pose with torso raised by 1-2 pixels for subtle breathing motion."
- Run frame 0: "left leg forward, right leg back, arms counter-swing."
- Run frame 1: "contact pose, legs near center, arms transitioning."
- Run frame 2: "right leg forward, left leg back, opposite arms."
- Run frame 3: "second contact pose, match cycle timing."
- Jump frame 0: "both knees tucked slightly upward, arms tighter to body."
- Fall frame 0: "legs extended downward, slight downward posture."
- Hurt frame 0: "brief hit reaction, slight backward lean."
- Attack frame 0: "quick forward slash anticipation pose, front arm extended."
- Attack frame 1: "follow-through slash pose, torso rotated slightly forward."

## 2) Enemy slime animation set

Canvas: `168x128`  
Naming:

- `enemy_slime_move_0.png`
- `enemy_slime_move_1.png`

Prompt:
"2D side-view platformer slime enemy, green jelly creature with two dark eyes, low wide silhouette, pixel art with clean outline. Frame X of 2-frame loop: alternate between slightly squashed and slightly stretched body for bounce motion. Solid flat magenta background #FF00FF. No text, watermark, logo, or UI. Subject centered and fully visible."

## 2b) Enemy shooter animation set

Canvas: `168x128`  
Naming:

- `enemy_shooter_idle_0.png`
- `enemy_shooter_idle_1.png`

Prompt:
"2D side-view platformer shooter enemy, compact turret creature, purple body, glowing eye visor, pixel art with clean silhouette. Frame X of 2-frame idle loop: subtle blink/light pulse only, keep body shape stable. Solid flat magenta background #FF00FF. No text, watermark, logo, or UI. Subject centered and fully visible."

## 2c) Boss enemy animation set

Canvas: `256x192`  
Naming:

- `enemy_boss_idle_0.png`
- `enemy_boss_idle_1.png`

Prompt:
"2D side-view platformer boss enemy, large armored creature, readable silhouette, intimidating but cartoon-stylized, pixel art. Frame X of 2-frame idle loop: subtle body pulse and eye glow shift, no pose jump. Solid flat magenta background #FF00FF. No text, watermark, logo, or UI. Subject centered and fully visible."

## 3) Coin spin animation set

Canvas: `96x96`  
Naming:

- `coin_spin_0.png`
- `coin_spin_1.png`
- `coin_spin_2.png`
- `coin_spin_3.png`

Prompt:
"2D platformer collectible gold coin, centered, pixel art, bright rim and inner highlight. Frame X of 4-frame spin cycle: progressively vary apparent coin width from full -> medium -> thin -> medium while preserving center position and style consistency. Solid flat magenta background #FF00FF. No text, watermark, logo, or UI."

## 4) Goal flag wave animation set

Canvas: `96x192`  
Naming:

- `goal_flag_wave_0.png`
- `goal_flag_wave_1.png`
- `goal_flag_wave_2.png`

Prompt:
"2D side-view platformer goal flag, silver vertical pole and red triangular flag, pixel art, clean silhouette. Frame X of 3-frame loop: flag cloth swings left-center-right while pole remains fixed. Solid flat magenta background #FF00FF. No text, watermark, logo, or UI. Object centered and fully visible."

## 5) Ground tile

Canvas: `96x96`  
Name:

- `tile_grass.png`

Prompt:
"Seamless 2D platformer terrain tile, bright grass top strip and brown dirt body, pixel art, tileable on all four edges, no perspective tilt. Solid flat magenta background #FF00FF only where tile is not painted. No text, watermark, logo, or UI."

## 5b) Enemy projectile

Canvas: `64x32`  
Name:

- `projectile_enemy.png`

Prompt:
"Small 2D side-view platformer enemy bullet sprite, bright orange energy bolt, compact oval shape, high contrast edge highlight, pixel art, readable at small size. Solid flat magenta background #FF00FF. No text, watermark, logo, or UI. Sprite centered with margin."

## 5c) Boss projectile

Canvas: `64x40`  
Name:

- `projectile_boss.png`

Prompt:
"Small 2D side-view platformer boss bullet sprite, hot pink-red energy orb with bright inner core, compact shape, high contrast edge highlight, pixel art, readable at small size. Solid flat magenta background #FF00FF. No text, watermark, logo, or UI. Sprite centered with margin."

## 6) Optional per-level backgrounds

Canvas for each: `1920x1080`  
Names:

- `background_level1.png` ... `background_level12.png`

Prompt template:
"2D side-view platformer background only, no foreground platforms, no characters, no text. Clean cartoon environment with distant hills and sky. Version theme: [insert theme, e.g. morning meadow / sunset cliffs / cool mountains]. Keep middle gameplay band uncluttered."

## Export checklist

- File names match `/Users/joy/Documents/Games 1/assets/sprites/README.md`
- PNG format
- Frame numbering starts at `0` and is contiguous
- Non-background assets use magenta `#FF00FF` background
- No cropped limbs or clipped silhouettes
