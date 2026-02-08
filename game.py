import json
import math
import os
from pathlib import Path
from typing import Any

import pygame


WIDTH, HEIGHT = 960, 540
FPS = 60
TITLE = "Nano Platformer"

TILE = 48
GRAVITY = 2200.0
PLAYER_BASE_SPEED = 320.0
PLAYER_BASE_JUMP = 850.0
START_LIVES = 3

PLAYER_BASE_MAX_HEALTH = 5
PLAYER_BASE_ATTACK_DAMAGE = 1
PLAYER_BASE_ATTACK_COOLDOWN = 0.35
PLAYER_ATTACK_ACTIVE_TIME = 0.16
ASSIST_HP_FACTORS = (1.0, 0.88, 0.78, 0.70)
ASSIST_PROJECTILE_FACTORS = (1.0, 0.94, 0.88, 0.82)
ASSIST_FIRE_INTERVAL_FACTORS = (1.0, 1.08, 1.16, 1.24)

UPGRADE_CAPS = {
    "vitality": 4,
    "blade": 4,
    "tempo": 4,
}

NANO_BG_COLOR = (255, 0, 255)
NANO_BG_TOLERANCE = 18

ASSET_DIR = Path(__file__).parent / "assets" / "sprites"
LEVELS_PATH = Path(__file__).parent / "levels" / "levels.json"
SAVE_PATH = Path(__file__).parent / "savegame.json"


DEFAULT_LEVELS: list[dict[str, Any]] = [
    {
        "name": "Green Start",
        "kind": "normal",
        "spawn": [80, 360],
        "solids": [
            [0, 492, 960, 48],
            [120, 400, 160, 24],
            [340, 320, 180, 24],
            [610, 250, 170, 24],
            [620, 410, 210, 24],
            [810, 350, 120, 24],
        ],
        "coins": [[205, 366], [430, 286], [690, 216], [725, 376], [870, 316]],
        "checkpoints": [[305, 328, 22, 72], [760, 338, 22, 72]],
        "enemies": [
            {
                "type": "walker",
                "x": 150,
                "y": 460,
                "w": 42,
                "h": 32,
                "patrol_left": 50,
                "patrol_right": 320,
                "speed": 120,
                "hp": 2,
                "touch_damage": 1,
            },
            {
                "type": "walker",
                "x": 650,
                "y": 218,
                "w": 42,
                "h": 32,
                "patrol_left": 610,
                "patrol_right": 780,
                "speed": 110,
                "hp": 2,
                "touch_damage": 1,
            },
            {
                "type": "shooter",
                "x": 825,
                "y": 318,
                "w": 42,
                "h": 32,
                "patrol_left": 820,
                "patrol_right": 930,
                "speed": 0,
                "hp": 3,
                "touch_damage": 1,
                "fire_interval": 1.6,
                "projectile_speed": 240,
            },
        ],
        "goal": [900, 254, 48, 96],
        "background": "background_level1.png",
    },
    {
        "name": "High Road",
        "kind": "normal",
        "spawn": [60, 360],
        "solids": [
            [0, 492, 960, 48],
            [160, 430, 140, 24],
            [350, 370, 140, 24],
            [520, 300, 140, 24],
            [700, 240, 150, 24],
            [820, 170, 120, 24],
            [650, 430, 180, 24],
        ],
        "coins": [[230, 396], [420, 336], [590, 266], [770, 206], [880, 136], [740, 396]],
        "checkpoints": [[372, 298, 22, 72], [845, 98, 22, 72]],
        "enemies": [
            {
                "type": "walker",
                "x": 240,
                "y": 460,
                "w": 42,
                "h": 32,
                "patrol_left": 120,
                "patrol_right": 420,
                "speed": 125,
                "hp": 2,
                "touch_damage": 1,
            },
            {
                "type": "shooter",
                "x": 540,
                "y": 268,
                "w": 42,
                "h": 32,
                "patrol_left": 530,
                "patrol_right": 650,
                "speed": 0,
                "hp": 3,
                "touch_damage": 1,
                "fire_interval": 1.5,
                "projectile_speed": 265,
            },
            {
                "type": "walker",
                "x": 700,
                "y": 208,
                "w": 42,
                "h": 32,
                "patrol_left": 700,
                "patrol_right": 850,
                "speed": 115,
                "hp": 3,
                "touch_damage": 1,
            },
        ],
        "goal": [895, 74, 48, 96],
        "background": "background_level2.png",
    },
    {
        "name": "Final Climb",
        "kind": "boss",
        "clear_enemies": True,
        "spawn": [70, 420],
        "solids": [
            [0, 492, 960, 48],
            [100, 430, 140, 24],
            [280, 370, 130, 24],
            [430, 300, 140, 24],
            [590, 350, 120, 24],
            [730, 280, 130, 24],
            [830, 210, 130, 24],
            [620, 430, 260, 24],
        ],
        "coins": [[160, 396], [340, 336], [500, 266], [650, 316], [790, 246], [890, 176], [720, 396]],
        "checkpoints": [[463, 228, 22, 72], [860, 138, 22, 72]],
        "enemies": [
            {
                "type": "boss",
                "x": 760,
                "y": 358,
                "w": 96,
                "h": 72,
                "patrol_left": 620,
                "patrol_right": 920,
                "speed": 92,
                "hp": 16,
                "touch_damage": 2,
                "fire_interval": 1.05,
                "projectile_speed": 270,
            }
        ],
        "goal": [910, 114, 48, 96],
        "background": "background_level3.png",
        "bonus_coins": 10,
    },
]


def _default_save() -> dict[str, Any]:
    return {
        "unlocked_level": 1,
        "bank_coins": 0,
        "completed_levels": [],
        "upgrades": {
            "vitality": 0,
            "blade": 0,
            "tempo": 0,
        },
    }


def load_save_data(level_count: int) -> dict[str, Any]:
    defaults = _default_save()
    if not SAVE_PATH.exists():
        return defaults

    try:
        raw = json.loads(SAVE_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return defaults

    save = defaults

    try:
        unlocked = int(raw.get("unlocked_level", 1))
    except (TypeError, ValueError):
        unlocked = 1
    save["unlocked_level"] = max(1, min(level_count, unlocked))

    try:
        bank = int(raw.get("bank_coins", 0))
    except (TypeError, ValueError):
        bank = 0
    save["bank_coins"] = max(0, bank)

    completed_raw = raw.get("completed_levels", [])
    completed: list[int] = []
    if isinstance(completed_raw, list):
        for item in completed_raw:
            try:
                value = int(item)
            except (TypeError, ValueError):
                continue
            if 1 <= value <= level_count:
                completed.append(value)
    save["completed_levels"] = sorted(set(completed))

    upgrades_raw = raw.get("upgrades", {})
    if isinstance(upgrades_raw, dict):
        for key in ("vitality", "blade", "tempo"):
            try:
                value = int(upgrades_raw.get(key, 0))
            except (TypeError, ValueError):
                value = 0
            save["upgrades"][key] = max(0, min(UPGRADE_CAPS[key], value))

    return save


def save_progress(payload: dict[str, Any]):
    clean = {
        "unlocked_level": int(payload.get("unlocked_level", 1)),
        "bank_coins": int(payload.get("bank_coins", 0)),
        "completed_levels": [int(x) for x in payload.get("completed_levels", [])],
        "upgrades": {
            "vitality": int(payload.get("upgrades", {}).get("vitality", 0)),
            "blade": int(payload.get("upgrades", {}).get("blade", 0)),
            "tempo": int(payload.get("upgrades", {}).get("tempo", 0)),
        },
    }
    try:
        SAVE_PATH.write_text(json.dumps(clean, indent=2), encoding="utf-8")
    except OSError:
        pass


def key_out_background(surface: pygame.Surface, color=(255, 0, 255), tolerance=18) -> pygame.Surface:
    result = surface.convert_alpha()
    tr, tg, tb = color
    width, height = result.get_size()
    result.lock()
    for y in range(height):
        for x in range(width):
            r, g, b, a = result.get_at((x, y))
            if (
                abs(r - tr) <= tolerance
                and abs(g - tg) <= tolerance
                and abs(b - tb) <= tolerance
            ):
                result.set_at((x, y), (r, g, b, 0))
            elif a == 0:
                result.set_at((x, y), (r, g, b, 255))
    result.unlock()
    return result


def load_image(
    filename: str,
    size: tuple[int, int] | None = None,
    remove_bg: bool = True,
) -> pygame.Surface | None:
    path = ASSET_DIR / filename
    if not path.exists():
        return None
    image = pygame.image.load(str(path))
    image = image.convert_alpha() if image.get_alpha() is not None else image.convert()
    if remove_bg:
        image = key_out_background(image, NANO_BG_COLOR, NANO_BG_TOLERANCE)
    if size is not None:
        image = pygame.transform.smoothscale(image, size)
    return image


def load_frames(prefix: str, size: tuple[int, int], remove_bg: bool = True) -> list[pygame.Surface]:
    frames: list[pygame.Surface] = []
    frame_idx = 0
    while True:
        frame = load_image(f"{prefix}_{frame_idx}.png", size, remove_bg=remove_bg)
        if frame is None:
            break
        frames.append(frame)
        frame_idx += 1
    return frames


def load_animation(candidates: list[str], size: tuple[int, int], fallback_frames: list[pygame.Surface]) -> list[pygame.Surface]:
    for name in candidates:
        frames = load_frames(name, size, remove_bg=True)
        if frames:
            return frames
        single = load_image(f"{name}.png", size, remove_bg=True)
        if single is not None:
            return [single]
    return [frame.copy() for frame in fallback_frames]


def safe_levels() -> list[dict[str, Any]]:
    if not LEVELS_PATH.exists():
        return DEFAULT_LEVELS

    def to_int(value: Any) -> int | None:
        try:
            return int(value)
        except (TypeError, ValueError):
            return None

    def to_float(value: Any) -> float | None:
        try:
            return float(value)
        except (TypeError, ValueError):
            return None

    try:
        data = json.loads(LEVELS_PATH.read_text(encoding="utf-8"))
        raw_levels = data.get("levels") if isinstance(data, dict) else data
        if not isinstance(raw_levels, list) or not raw_levels:
            return DEFAULT_LEVELS

        parsed: list[dict[str, Any]] = []
        for raw in raw_levels:
            if not isinstance(raw, dict):
                continue

            spawn_raw = raw.get("spawn")
            goal_raw = raw.get("goal")
            solids_raw = raw.get("solids")
            coins_raw = raw.get("coins")
            enemies_raw = raw.get("enemies")
            checkpoints_raw = raw.get("checkpoints", [])

            if not isinstance(spawn_raw, list) or len(spawn_raw) != 2:
                continue
            if not isinstance(goal_raw, list) or len(goal_raw) != 4:
                continue
            if not isinstance(solids_raw, list):
                continue
            if not isinstance(coins_raw, list):
                continue
            if not isinstance(enemies_raw, list):
                continue
            if not isinstance(checkpoints_raw, list):
                checkpoints_raw = []

            spawn_x, spawn_y = to_int(spawn_raw[0]), to_int(spawn_raw[1])
            goal_x, goal_y, goal_w, goal_h = (
                to_int(goal_raw[0]),
                to_int(goal_raw[1]),
                to_int(goal_raw[2]),
                to_int(goal_raw[3]),
            )
            if None in (spawn_x, spawn_y, goal_x, goal_y, goal_w, goal_h):
                continue
            if goal_w <= 0 or goal_h <= 0:
                continue

            solids: list[list[int]] = []
            for rect in solids_raw:
                if not isinstance(rect, list) or len(rect) != 4:
                    continue
                x, y, w, h = to_int(rect[0]), to_int(rect[1]), to_int(rect[2]), to_int(rect[3])
                if None in (x, y, w, h) or w <= 0 or h <= 0:
                    continue
                solids.append([x, y, w, h])
            if not solids:
                continue

            coins: list[list[int]] = []
            for point in coins_raw:
                if not isinstance(point, list) or len(point) != 2:
                    continue
                x, y = to_int(point[0]), to_int(point[1])
                if None in (x, y):
                    continue
                coins.append([x, y])

            checkpoints: list[list[int]] = []
            for marker in checkpoints_raw:
                if not isinstance(marker, list) or len(marker) != 4:
                    continue
                x, y, w, h = to_int(marker[0]), to_int(marker[1]), to_int(marker[2]), to_int(marker[3])
                if None in (x, y, w, h) or w <= 0 or h <= 0:
                    continue
                checkpoints.append([x, y, w, h])

            enemies: list[dict[str, Any]] = []
            for enemy in enemies_raw:
                if not isinstance(enemy, dict):
                    continue

                enemy_type = str(enemy.get("type", "walker")).strip().lower()
                if enemy_type not in {"walker", "shooter", "boss"}:
                    enemy_type = "walker"

                x = to_int(enemy.get("x"))
                y = to_int(enemy.get("y"))
                w = to_int(enemy.get("w"))
                h = to_int(enemy.get("h"))
                patrol_left = to_int(enemy.get("patrol_left", enemy.get("x")))
                patrol_right = to_int(enemy.get("patrol_right", enemy.get("x", 0) + enemy.get("w", 0)))
                speed = to_float(enemy.get("speed", 100))
                hp = to_int(enemy.get("hp", 2))
                touch_damage = to_int(enemy.get("touch_damage", 1))
                fire_interval = to_float(enemy.get("fire_interval", 1.5))
                projectile_speed = to_float(enemy.get("projectile_speed", 240))

                if None in (x, y, w, h, patrol_left, patrol_right, speed, hp, touch_damage):
                    continue
                if w <= 0 or h <= 0 or hp <= 0:
                    continue

                enemies.append(
                    {
                        "type": enemy_type,
                        "x": x,
                        "y": y,
                        "w": w,
                        "h": h,
                        "patrol_left": patrol_left,
                        "patrol_right": patrol_right,
                        "speed": speed,
                        "hp": hp,
                        "touch_damage": touch_damage,
                        "fire_interval": 1.5 if fire_interval is None else max(0.35, fire_interval),
                        "projectile_speed": 220.0 if projectile_speed is None else max(80.0, projectile_speed),
                    }
                )

            kind_raw = str(raw.get("kind", "normal")).strip().lower()
            kind = "boss" if kind_raw == "boss" else "normal"
            clear_enemies = bool(raw.get("clear_enemies", kind == "boss"))

            bonus_coins_raw = to_int(raw.get("bonus_coins", 4 if kind == "normal" else 12))
            bonus_coins = 4 if bonus_coins_raw is None else max(0, bonus_coins_raw)

            parsed.append(
                {
                    "name": str(raw.get("name", f"Level {len(parsed) + 1}")),
                    "kind": kind,
                    "clear_enemies": clear_enemies,
                    "bonus_coins": bonus_coins,
                    "spawn": [spawn_x, spawn_y],
                    "solids": solids,
                    "coins": coins,
                    "checkpoints": checkpoints,
                    "enemies": enemies,
                    "goal": [goal_x, goal_y, goal_w, goal_h],
                    "background": raw.get("background") if isinstance(raw.get("background"), str) else None,
                }
            )

        return parsed if parsed else DEFAULT_LEVELS
    except (OSError, json.JSONDecodeError):
        return DEFAULT_LEVELS


def make_fallback_player_pose(size: tuple[int, int], torso_shift: int = 0, leg_shift: int = 0, arm_shift: int = 0) -> pygame.Surface:
    surf = pygame.Surface(size, pygame.SRCALPHA)
    body_top = 24 + torso_shift
    pygame.draw.rect(surf, (46, 56, 64), (10, 8 + torso_shift, 20, 20), border_radius=6)
    pygame.draw.rect(surf, (52, 141, 232), (8, body_top, 24, 20), border_radius=6)
    pygame.draw.rect(surf, (28, 93, 173), (8 + leg_shift, body_top + 18, 10, 12), border_radius=3)
    pygame.draw.rect(surf, (28, 93, 173), (22 - leg_shift, body_top + 18, 10, 12), border_radius=3)
    pygame.draw.rect(surf, (244, 206, 168), (4, body_top + 5 + arm_shift, 5, 10), border_radius=3)
    pygame.draw.rect(surf, (244, 206, 168), (31, body_top + 5 - arm_shift, 5, 10), border_radius=3)
    return surf


def make_fallback_enemy_frame(size=(42, 32), squash: int = 0) -> pygame.Surface:
    surf = pygame.Surface(size, pygame.SRCALPHA)
    h = 24 - squash
    y = 6 + squash // 2
    pygame.draw.ellipse(surf, (131, 212, 122), (0, y, 42, h))
    pygame.draw.circle(surf, (20, 20, 20), (12, y + h // 2), 3)
    pygame.draw.circle(surf, (20, 20, 20), (30, y + h // 2), 3)
    return surf


def make_fallback_shooter_frame(size=(42, 32), blink: bool = False) -> pygame.Surface:
    surf = pygame.Surface(size, pygame.SRCALPHA)
    pygame.draw.rect(surf, (133, 115, 219), (4, 6, 34, 22), border_radius=6)
    eye_color = (255, 240, 111) if not blink else (255, 120, 88)
    pygame.draw.rect(surf, eye_color, (11, 14, 20, 6), border_radius=3)
    pygame.draw.rect(surf, (76, 63, 128), (34, 12, 8, 10), border_radius=2)
    return surf


def make_fallback_boss_frame(size=(96, 72), pulse: int = 0) -> pygame.Surface:
    surf = pygame.Surface(size, pygame.SRCALPHA)
    pygame.draw.rect(surf, (115, 68, 68), (8, 8 + pulse, 80, 56 - pulse * 2), border_radius=12)
    pygame.draw.rect(surf, (172, 93, 72), (16, 20, 64, 32), border_radius=10)
    pygame.draw.circle(surf, (245, 219, 111), (36, 36), 7)
    pygame.draw.circle(surf, (245, 219, 111), (60, 36), 7)
    return surf


def make_fallback_coin_frame(size=(24, 24), width_scale: float = 1.0) -> pygame.Surface:
    surf = pygame.Surface(size, pygame.SRCALPHA)
    cx, cy = size[0] // 2, size[1] // 2
    w = max(6, int(size[0] * width_scale))
    rect = pygame.Rect(cx - w // 2, 0, w, size[1])
    pygame.draw.ellipse(surf, (255, 214, 10), rect)
    inner = rect.inflate(-4, -4)
    pygame.draw.ellipse(surf, (255, 244, 173), inner)
    return surf


def make_fallback_tile(size=(48, 48)) -> pygame.Surface:
    surf = pygame.Surface(size, pygame.SRCALPHA)
    pygame.draw.rect(surf, (88, 188, 97), (0, 0, size[0], 14))
    pygame.draw.rect(surf, (114, 81, 53), (0, 14, size[0], size[1] - 14))
    for x in range(0, size[0], 8):
        pygame.draw.line(surf, (96, 65, 41), (x, 14), (x, size[1]), 1)
    return surf


def make_fallback_goal_frame(size=(48, 96), wave_offset: int = 0) -> pygame.Surface:
    surf = pygame.Surface(size, pygame.SRCALPHA)
    pygame.draw.rect(surf, (210, 210, 210), (6, 0, 6, size[1]))
    top = 12 + wave_offset
    mid = 22
    bot = 34 - wave_offset
    pygame.draw.polygon(surf, (255, 80, 80), [(12, top), (44, mid), (12, bot)])
    return surf


def make_fallback_projectile(size=(14, 8), color=(255, 132, 80)) -> pygame.Surface:
    surf = pygame.Surface(size, pygame.SRCALPHA)
    pygame.draw.ellipse(surf, color, (0, 0, size[0], size[1]))
    pygame.draw.ellipse(surf, (255, 218, 170), (2, 2, size[0] - 4, size[1] - 4))
    return surf


def load_player_animations() -> dict[str, list[pygame.Surface]]:
    fallback = {
        "idle": [
            make_fallback_player_pose((40, 56), 0, 0, 0),
            make_fallback_player_pose((40, 56), 1, 0, 0),
        ],
        "run": [
            make_fallback_player_pose((40, 56), 0, -2, 1),
            make_fallback_player_pose((40, 56), 1, 2, -1),
            make_fallback_player_pose((40, 56), 0, 2, -1),
            make_fallback_player_pose((40, 56), -1, -2, 1),
        ],
        "jump": [make_fallback_player_pose((40, 56), -1, 1, 1)],
        "fall": [make_fallback_player_pose((40, 56), 1, -1, -1)],
        "hurt": [make_fallback_player_pose((40, 56), 0, 0, 0)],
        "attack": [
            make_fallback_player_pose((40, 56), 0, -1, 2),
            make_fallback_player_pose((40, 56), 0, 1, 3),
        ],
    }
    return {
        "idle": load_animation(["player_idle", "player"], (40, 56), fallback["idle"]),
        "run": load_animation(["player_run", "player"], (40, 56), fallback["run"]),
        "jump": load_animation(["player_jump", "player"], (40, 56), fallback["jump"]),
        "fall": load_animation(["player_fall", "player"], (40, 56), fallback["fall"]),
        "hurt": load_animation(["player_hurt", "player"], (40, 56), fallback["hurt"]),
        "attack": load_animation(["player_attack", "player"], (40, 56), fallback["attack"]),
    }


def load_walker_frames() -> list[pygame.Surface]:
    fallback = [make_fallback_enemy_frame((42, 32), 0), make_fallback_enemy_frame((42, 32), 4)]
    return load_animation(["enemy_slime_move", "enemy_slime_idle", "enemy_slime"], (42, 32), fallback)


def load_shooter_frames() -> list[pygame.Surface]:
    fallback = [
        make_fallback_shooter_frame((42, 32), False),
        make_fallback_shooter_frame((42, 32), True),
    ]
    return load_animation(["enemy_shooter_idle", "enemy_shooter", "enemy_turret"], (42, 32), fallback)


def load_boss_frames() -> list[pygame.Surface]:
    fallback = [make_fallback_boss_frame((96, 72), 0), make_fallback_boss_frame((96, 72), 2)]
    return load_animation(["enemy_boss_idle", "enemy_boss"], (96, 72), fallback)


def load_coin_frames() -> list[pygame.Surface]:
    fallback = [
        make_fallback_coin_frame((24, 24), 1.0),
        make_fallback_coin_frame((24, 24), 0.6),
        make_fallback_coin_frame((24, 24), 0.35),
        make_fallback_coin_frame((24, 24), 0.6),
    ]
    return load_animation(["coin_spin", "coin"], (24, 24), fallback)


def load_goal_frames() -> list[pygame.Surface]:
    fallback = [
        make_fallback_goal_frame((48, 96), -3),
        make_fallback_goal_frame((48, 96), 0),
        make_fallback_goal_frame((48, 96), 3),
    ]
    return load_animation(["goal_flag_wave", "goal_flag"], (48, 96), fallback)


def resolve_tile() -> pygame.Surface:
    loaded = load_image("tile_grass.png", (TILE, TILE), remove_bg=True)
    if loaded is not None:
        return loaded
    return make_fallback_tile((TILE, TILE))


def resolve_projectile_sprite() -> pygame.Surface:
    loaded = load_image("projectile_enemy.png", (14, 8), remove_bg=True)
    if loaded is not None:
        return loaded
    return make_fallback_projectile((14, 8), (255, 132, 80))


def resolve_boss_projectile_sprite() -> pygame.Surface:
    loaded = load_image("projectile_boss.png", (16, 10), remove_bg=True)
    if loaded is not None:
        return loaded
    return make_fallback_projectile((16, 10), (255, 96, 124))


def format_clock(total_seconds: float) -> str:
    seconds = int(max(0.0, total_seconds))
    mm = seconds // 60
    ss = seconds % 60
    return f"{mm:02d}:{ss:02d}"


class Player:
    def __init__(self, position: tuple[float, float], animations: dict[str, list[pygame.Surface]]):
        self.spawn = pygame.Vector2(position)
        self.pos = pygame.Vector2(position)
        self.vel = pygame.Vector2(0, 0)
        self.size = pygame.Vector2(40, 56)
        self.rect = pygame.Rect(int(self.pos.x), int(self.pos.y), int(self.size.x), int(self.size.y))

        self.anim_right = animations
        self.anim_left = {
            state: [pygame.transform.flip(frame, True, False) for frame in frames]
            for state, frames in animations.items()
        }

        self.facing = 1
        self.on_ground = False
        self.invuln_timer = 0.0

        self.max_health = PLAYER_BASE_MAX_HEALTH
        self.health = PLAYER_BASE_MAX_HEALTH
        self.attack_damage = PLAYER_BASE_ATTACK_DAMAGE
        self.attack_cooldown_value = PLAYER_BASE_ATTACK_COOLDOWN
        self.move_speed = PLAYER_BASE_SPEED
        self.jump_speed = PLAYER_BASE_JUMP

        self.attack_timer = 0.0
        self.attack_cooldown = 0.0
        self.attack_id = 0

        self.anim_state = "idle"
        self.anim_time = 0.0
        self.anim_fps = {
            "idle": 4.0,
            "run": 10.0,
            "jump": 1.0,
            "fall": 1.0,
            "hurt": 8.0,
            "attack": 12.0,
        }

    def apply_stats(
        self,
        max_health: int,
        attack_damage: int,
        attack_cooldown_value: float,
        move_speed: float,
        jump_speed: float,
        heal_to_full: bool,
    ):
        self.max_health = max(1, max_health)
        self.attack_damage = max(1, attack_damage)
        self.attack_cooldown_value = max(0.12, attack_cooldown_value)
        self.move_speed = max(150.0, move_speed)
        self.jump_speed = max(500.0, jump_speed)
        if heal_to_full:
            self.health = self.max_health
        else:
            self.health = min(self.health, self.max_health)

    def _set_state(self, state: str):
        if self.anim_state != state:
            self.anim_state = state
            self.anim_time = 0.0

    def respawn(self, full_heal: bool = True):
        self.pos.update(self.spawn)
        self.vel.update(0, 0)
        self.rect.topleft = (int(self.pos.x), int(self.pos.y))
        self.invuln_timer = 1.2
        if full_heal:
            self.health = self.max_health

    def start_attack(self):
        if self.attack_cooldown > 0:
            return
        self.attack_timer = PLAYER_ATTACK_ACTIVE_TIME
        self.attack_cooldown = self.attack_cooldown_value
        self.attack_id += 1

    def take_damage(self, amount: int) -> bool:
        if self.invuln_timer > 0:
            return False
        self.health = max(0, self.health - max(1, amount))
        self.invuln_timer = 0.9
        return True

    def attack_rect(self) -> pygame.Rect | None:
        if self.attack_timer <= 0:
            return None
        width = 42
        height = 30
        y = self.rect.centery - height // 2
        if self.facing >= 0:
            x = self.rect.right - 2
        else:
            x = self.rect.left - width + 2
        return pygame.Rect(x, y, width, height)

    def update(self, dt: float, move: float, jump_pressed: bool, attack_pressed: bool, solids: list[pygame.Rect]):
        if self.invuln_timer > 0:
            self.invuln_timer -= dt
        if self.attack_cooldown > 0:
            self.attack_cooldown -= dt
        if self.attack_timer > 0:
            self.attack_timer -= dt

        if attack_pressed:
            self.start_attack()

        speed_scale = 0.75 if self.attack_timer > 0 else 1.0
        self.vel.x = move * self.move_speed * speed_scale

        if move < 0:
            self.facing = -1
        elif move > 0:
            self.facing = 1

        if jump_pressed and self.on_ground:
            self.vel.y = -self.jump_speed
            self.on_ground = False

        self.vel.y += GRAVITY * dt

        self.pos.x += self.vel.x * dt
        self.rect.x = int(self.pos.x)
        for tile in solids:
            if self.rect.colliderect(tile):
                if self.vel.x > 0:
                    self.rect.right = tile.left
                elif self.vel.x < 0:
                    self.rect.left = tile.right
                self.pos.x = float(self.rect.x)

        self.pos.y += self.vel.y * dt
        self.rect.y = int(self.pos.y)
        self.on_ground = False
        for tile in solids:
            if self.rect.colliderect(tile):
                if self.vel.y > 0:
                    self.rect.bottom = tile.top
                    self.on_ground = True
                elif self.vel.y < 0:
                    self.rect.top = tile.bottom
                self.vel.y = 0
                self.pos.y = float(self.rect.y)

        if self.attack_timer > 0:
            self._set_state("attack")
        elif self.invuln_timer > 0 and self.on_ground:
            self._set_state("hurt")
        elif not self.on_ground:
            self._set_state("jump" if self.vel.y < 0 else "fall")
        elif abs(self.vel.x) > 12:
            self._set_state("run")
        else:
            self._set_state("idle")

        self.anim_time += dt

    def draw(self, screen: pygame.Surface):
        if self.invuln_timer > 0 and int(self.invuln_timer * 20) % 2 == 0:
            return
        bank = self.anim_right if self.facing >= 0 else self.anim_left
        frames = bank[self.anim_state]
        fps = self.anim_fps.get(self.anim_state, 8.0)
        frame_idx = int(self.anim_time * fps) % len(frames)
        screen.blit(frames[frame_idx], self.rect.topleft)


class Projectile:
    def __init__(
        self,
        center: tuple[int, int],
        velocity: tuple[float, float],
        damage: int,
        image: pygame.Surface,
    ):
        self.image = image
        self.pos = pygame.Vector2(center)
        self.vel = pygame.Vector2(velocity)
        self.damage = max(1, damage)
        self.alive = True
        self.life = 4.0
        self.rect = self.image.get_rect(center=center)

    def update(self, dt: float, solids: list[pygame.Rect]):
        if not self.alive:
            return

        self.life -= dt
        if self.life <= 0:
            self.alive = False
            return

        self.pos += self.vel * dt
        self.rect.center = (int(self.pos.x), int(self.pos.y))

        if (
            self.rect.right < -90
            or self.rect.left > WIDTH + 90
            or self.rect.bottom < -90
            or self.rect.top > HEIGHT + 90
        ):
            self.alive = False
            return

        for tile in solids:
            if self.rect.colliderect(tile):
                self.alive = False
                return

    def draw(self, screen: pygame.Surface):
        image = self.image if self.vel.x >= 0 else pygame.transform.flip(self.image, True, False)
        screen.blit(image, image.get_rect(center=self.rect.center).topleft)


class Enemy:
    def __init__(
        self,
        rect: pygame.Rect,
        enemy_type: str,
        patrol_left: int,
        patrol_right: int,
        speed: float,
        hp: int,
        touch_damage: int,
        frames: list[pygame.Surface],
        projectile_image: pygame.Surface,
        fire_interval: float = 1.5,
        projectile_speed: float = 240.0,
    ):
        self.rect = rect.copy()
        self.enemy_type = enemy_type
        self.patrol_left = patrol_left
        self.patrol_right = patrol_right
        self.speed = speed
        self.direction = 1

        self.max_hp = max(1, hp)
        self.hp = max(1, hp)
        self.touch_damage = max(1, touch_damage)

        self.frames_right = [frame.copy() for frame in frames]
        self.frames_left = [pygame.transform.flip(frame, True, False) for frame in frames]
        self.anim_time = 0.0

        self.last_hit_attack_id = -1
        self.hit_flash_timer = 0.0
        self.alive = True

        self.fire_interval = max(0.35, fire_interval)
        self.fire_timer = self.fire_interval * 0.65
        self.projectile_speed = max(80.0, projectile_speed)
        self.projectile_image = projectile_image

    def apply_attack(self, attack_id: int, damage: int):
        if not self.alive:
            return
        if self.last_hit_attack_id == attack_id:
            return

        self.last_hit_attack_id = attack_id
        self.hp -= max(1, damage)
        self.hit_flash_timer = 0.12
        if self.hp <= 0:
            self.alive = False

    def _spawn_boss_burst(self, player_rect: pygame.Rect) -> list[Projectile]:
        to_player = pygame.Vector2(
            player_rect.centerx - self.rect.centerx,
            player_rect.centery - self.rect.centery,
        )
        if to_player.length_squared() < 0.001:
            to_player = pygame.Vector2(1, 0)
        to_player = to_player.normalize()

        spawned: list[Projectile] = []
        for angle in (-14, -6, 0, 6, 14):
            v = to_player.rotate(angle) * self.projectile_speed
            spawned.append(
                Projectile(
                    center=(self.rect.centerx, self.rect.centery - 6),
                    velocity=(v.x, v.y),
                    damage=self.touch_damage,
                    image=self.projectile_image,
                )
            )
        return spawned

    def update(self, dt: float, player_rect: pygame.Rect) -> list[Projectile]:
        if not self.alive:
            return []

        self.anim_time += dt
        if self.hit_flash_timer > 0:
            self.hit_flash_timer -= dt

        spawned: list[Projectile] = []

        if self.enemy_type == "shooter":
            self.direction = 1 if player_rect.centerx >= self.rect.centerx else -1
            self.fire_timer -= dt

            dx = abs(player_rect.centerx - self.rect.centerx)
            dy = abs(player_rect.centery - self.rect.centery)
            if self.fire_timer <= 0 and dx < 470 and dy < 150:
                vx = self.projectile_speed * self.direction
                center = (
                    self.rect.centerx + self.direction * (self.rect.width // 2 + 4),
                    self.rect.centery - 2,
                )
                spawned.append(
                    Projectile(
                        center=center,
                        velocity=(vx, 0.0),
                        damage=self.touch_damage,
                        image=self.projectile_image,
                    )
                )
                self.fire_timer = self.fire_interval

        elif self.enemy_type == "boss":
            self.rect.x += int(self.speed * self.direction * dt)
            if self.rect.left <= self.patrol_left:
                self.rect.left = self.patrol_left
                self.direction = 1
            elif self.rect.right >= self.patrol_right:
                self.rect.right = self.patrol_right
                self.direction = -1

            self.fire_timer -= dt
            if self.fire_timer <= 0:
                spawned.extend(self._spawn_boss_burst(player_rect))
                self.fire_timer = self.fire_interval

        else:
            self.rect.x += int(self.speed * self.direction * dt)
            if self.rect.left <= self.patrol_left:
                self.rect.left = self.patrol_left
                self.direction = 1
            elif self.rect.right >= self.patrol_right:
                self.rect.right = self.patrol_right
                self.direction = -1

        return spawned

    def draw(self, screen: pygame.Surface):
        if not self.alive:
            return

        bank = self.frames_right if self.direction >= 0 else self.frames_left
        fps = 4.0 if self.enemy_type == "boss" else (6.0 if self.enemy_type == "shooter" else 7.5)
        frame_idx = int(self.anim_time * fps) % len(bank)
        image = bank[frame_idx]

        if self.hit_flash_timer > 0 and int(self.hit_flash_timer * 60) % 2 == 0:
            tinted = image.copy()
            tinted.fill((255, 255, 255, 120), special_flags=pygame.BLEND_RGBA_ADD)
            image = tinted

        screen.blit(image, self.rect.topleft)

        if self.hp < self.max_hp:
            bar_h = 7 if self.enemy_type == "boss" else 5
            bar_w = self.rect.width
            y = self.rect.top - (10 if self.enemy_type == "boss" else 7)
            bg = pygame.Rect(self.rect.left, y, bar_w, bar_h)
            fg = pygame.Rect(self.rect.left, y, int(bar_w * (self.hp / self.max_hp)), bar_h)
            pygame.draw.rect(screen, (60, 20, 20), bg)
            pygame.draw.rect(screen, (220, 70, 70), fg)


class Coin:
    def __init__(self, center: tuple[int, int], frames: list[pygame.Surface]):
        self.base_center = pygame.Vector2(center)
        self.frames = [frame.copy() for frame in frames]
        self.rect = self.frames[0].get_rect(center=center)
        self.t = 0.0

    def update(self, dt: float):
        self.t += dt
        bob = math.sin(self.t * 4.0) * 5.0
        self.rect.center = (int(self.base_center.x), int(self.base_center.y + bob))

    def draw(self, screen: pygame.Surface):
        frame_idx = int(self.t * 12.0) % len(self.frames)
        image = self.frames[frame_idx]
        draw_rect = image.get_rect(center=self.rect.center)
        screen.blit(image, draw_rect.topleft)


class Checkpoint:
    def __init__(self, rect: pygame.Rect):
        self.rect = rect.copy()
        self.active = False

    def spawn_point(self, player_size: pygame.Vector2) -> tuple[float, float]:
        return (self.rect.centerx - player_size.x * 0.5, self.rect.top - player_size.y - 2)

    def draw(self, screen: pygame.Surface):
        pole = pygame.Rect(self.rect.centerx - 2, self.rect.top, 4, self.rect.height)
        pygame.draw.rect(screen, (210, 210, 220), pole)

        flag_color = (58, 204, 94) if self.active else (242, 182, 66)
        wave = 4 if self.active else 0
        pygame.draw.polygon(
            screen,
            flag_color,
            [
                (self.rect.centerx + 2, self.rect.top + 6),
                (self.rect.right + wave, self.rect.top + 14),
                (self.rect.centerx + 2, self.rect.top + 24),
            ],
        )


class Goal:
    def __init__(self, rect: pygame.Rect, frames: list[pygame.Surface]):
        self.rect = rect.copy()
        self.frames = [frame.copy() for frame in frames]
        self.t = 0.0

    def update(self, dt: float):
        self.t += dt

    def draw(self, screen: pygame.Surface):
        frame_idx = int(self.t * 6.0) % len(self.frames)
        screen.blit(self.frames[frame_idx], self.rect.topleft)


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(TITLE)
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("consolas", 22)
        self.small_font = pygame.font.SysFont("consolas", 18)
        self.big_font = pygame.font.SysFont("consolas", 44, bold=True)

        self.levels = safe_levels()

        self.save = load_save_data(len(self.levels))
        self.unlocked_level_count = max(1, min(len(self.levels), int(self.save.get("unlocked_level", 1))))
        self.completed_levels = set(int(x) for x in self.save.get("completed_levels", []))
        self.bank_coins = int(self.save.get("bank_coins", 0))
        self.upgrades = dict(self.save.get("upgrades", {"vitality": 0, "blade": 0, "tempo": 0}))

        self.player_animations = load_player_animations()
        self.walker_frames = load_walker_frames()
        self.shooter_frames = load_shooter_frames()
        self.boss_frames = load_boss_frames()
        self.coin_frames = load_coin_frames()
        self.goal_frames = load_goal_frames()
        self.tile_img = resolve_tile()
        self.projectile_img = resolve_projectile_sprite()
        self.boss_projectile_img = resolve_boss_projectile_sprite()

        self.background_cache: dict[str, pygame.Surface | None] = {}
        self.background_img: pygame.Surface | None = None

        self.solids: list[pygame.Rect] = []
        self.coins: list[Coin] = []
        self.enemies: list[Enemy] = []
        self.projectiles: list[Projectile] = []
        self.checkpoints: list[Checkpoint] = []
        self.current_checkpoint_idx = -1

        self.goal: Goal | None = None
        self.player = Player((80, HEIGHT - 180), self.player_animations)

        self.current_level_idx = 0
        self.selected_level_idx = max(0, self.unlocked_level_count - 1)
        self.pending_next_level_idx: int | None = None

        self.total_coins = 0
        self.collected = 0
        self.lives = START_LIVES
        self.state = "map"
        self.level_name = ""
        self.level_kind = "normal"
        self.clear_enemies_required = False
        self.level_bonus_coins = 0

        self.message = ""
        self.message_timer = 0.0
        self.play_clock_seconds = 0.0

        self.shop_life_bought = False
        self.level_deaths: dict[int, int] = {}
        self.current_assist_level = 0
        self.current_assist_hp_factor = 1.0
        self.current_assist_proj_factor = 1.0
        self.current_assist_fire_factor = 1.0

        self._apply_upgrades_to_player(heal_to_full=True)
        self._set_message("Select a stage to begin your campaign", duration=2.0)

    def _set_message(self, text: str, duration: float = 1.8):
        self.message = text
        self.message_timer = duration

    def _tick_message(self, dt: float):
        if self.message_timer > 0:
            self.message_timer -= dt
            if self.message_timer <= 0:
                self.message = ""

    def _sync_save(self):
        payload = {
            "unlocked_level": self.unlocked_level_count,
            "bank_coins": self.bank_coins,
            "completed_levels": sorted(self.completed_levels),
            "upgrades": self.upgrades,
        }
        save_progress(payload)

    def _assist_factors(self, assist_level: int) -> tuple[float, float, float]:
        lvl = max(0, min(assist_level, 3))
        return (
            ASSIST_HP_FACTORS[lvl],
            ASSIST_PROJECTILE_FACTORS[lvl],
            ASSIST_FIRE_INTERVAL_FACTORS[lvl],
        )

    def _update_assist_for_level(self, level_idx: int):
        deaths = int(self.level_deaths.get(level_idx + 1, 0))
        assist_level = min(3, deaths // 2)
        hp_factor, proj_factor, fire_factor = self._assist_factors(assist_level)

        self.current_assist_level = assist_level
        self.current_assist_hp_factor = hp_factor
        self.current_assist_proj_factor = proj_factor
        self.current_assist_fire_factor = fire_factor

    def _apply_live_assist_upgrade(self, new_assist_level: int):
        if new_assist_level <= self.current_assist_level:
            return

        old_hp, old_proj, old_fire = self._assist_factors(self.current_assist_level)
        new_hp, new_proj, new_fire = self._assist_factors(new_assist_level)

        hp_ratio = new_hp / old_hp
        proj_ratio = new_proj / old_proj
        fire_ratio = new_fire / old_fire

        for enemy in self.enemies:
            enemy.max_hp = max(1, int(math.ceil(enemy.max_hp * hp_ratio)))
            enemy.hp = min(enemy.max_hp, max(1, int(math.ceil(enemy.hp * hp_ratio))))
            enemy.projectile_speed = max(70.0, enemy.projectile_speed * proj_ratio)
            enemy.fire_interval = max(0.30, enemy.fire_interval * fire_ratio)
            enemy.fire_timer = max(0.1, enemy.fire_timer * fire_ratio)

        self.current_assist_level = new_assist_level
        self.current_assist_hp_factor = new_hp
        self.current_assist_proj_factor = new_proj
        self.current_assist_fire_factor = new_fire
        self._set_message(f"Assist level increased to {new_assist_level}", duration=1.6)

    def _upgrade_cost(self, key: str) -> int:
        tier = int(self.upgrades.get(key, 0))
        if key == "vitality":
            return 14 + tier * 10
        if key == "blade":
            return 16 + tier * 11
        return 13 + tier * 9

    def _apply_upgrades_to_player(self, heal_to_full: bool):
        vitality = int(self.upgrades.get("vitality", 0))
        blade = int(self.upgrades.get("blade", 0))
        tempo = int(self.upgrades.get("tempo", 0))

        max_health = PLAYER_BASE_MAX_HEALTH + vitality
        attack_damage = PLAYER_BASE_ATTACK_DAMAGE + blade
        attack_cd = max(0.13, PLAYER_BASE_ATTACK_COOLDOWN * (0.9 ** tempo))
        move_speed = PLAYER_BASE_SPEED + tempo * 16.0
        jump_speed = PLAYER_BASE_JUMP + tempo * 14.0

        self.player.apply_stats(
            max_health=max_health,
            attack_damage=attack_damage,
            attack_cooldown_value=attack_cd,
            move_speed=move_speed,
            jump_speed=jump_speed,
            heal_to_full=heal_to_full,
        )

    def _cached_background(self, filename: str | None) -> pygame.Surface | None:
        if not filename:
            return None
        if filename not in self.background_cache:
            self.background_cache[filename] = load_image(filename, (WIDTH, HEIGHT), remove_bg=False)
        return self.background_cache[filename]

    def _spawn_for_checkpoint(self, idx: int):
        checkpoint = self.checkpoints[idx]
        spawn_x, spawn_y = checkpoint.spawn_point(self.player.size)
        self.player.spawn = pygame.Vector2((spawn_x, spawn_y))

    def _activate_checkpoint(self, idx: int):
        if idx <= self.current_checkpoint_idx:
            return
        self.current_checkpoint_idx = idx
        for i, checkpoint in enumerate(self.checkpoints):
            checkpoint.active = i <= idx
        self._spawn_for_checkpoint(idx)
        self._set_message("Checkpoint reached")

    def _load_level(self, level_idx: int, reset_lives: bool):
        level = self.levels[level_idx]
        self._update_assist_for_level(level_idx)
        self.current_level_idx = level_idx
        self.level_name = str(level.get("name", f"Level {level_idx + 1}"))
        self.level_kind = str(level.get("kind", "normal"))
        self.clear_enemies_required = bool(level.get("clear_enemies", self.level_kind == "boss"))
        self.level_bonus_coins = int(level.get("bonus_coins", 4 if self.level_kind == "normal" else 12))

        self.solids = [pygame.Rect(int(x), int(y), int(w), int(h)) for x, y, w, h in level["solids"]]
        self.coins = [Coin((int(x), int(y)), self.coin_frames) for x, y in level["coins"]]

        self.checkpoints = [Checkpoint(pygame.Rect(int(x), int(y), int(w), int(h))) for x, y, w, h in level.get("checkpoints", [])]
        self.current_checkpoint_idx = -1

        self.enemies = []
        for entry in level["enemies"]:
            rect = pygame.Rect(int(entry["x"]), int(entry["y"]), int(entry["w"]), int(entry["h"]))
            enemy_type = str(entry.get("type", "walker"))
            if enemy_type == "boss":
                frames = self.boss_frames
                proj = self.boss_projectile_img
            elif enemy_type == "shooter":
                frames = self.shooter_frames
                proj = self.projectile_img
            else:
                frames = self.walker_frames
                proj = self.projectile_img

            enemy = Enemy(
                rect=rect,
                enemy_type=enemy_type,
                patrol_left=int(entry["patrol_left"]),
                patrol_right=int(entry["patrol_right"]),
                speed=float(entry.get("speed", 110)),
                hp=max(1, int(math.ceil(float(entry.get("hp", 2)) * self.current_assist_hp_factor))),
                touch_damage=int(entry.get("touch_damage", 1)),
                frames=frames,
                projectile_image=proj,
                fire_interval=float(entry.get("fire_interval", 1.5)) * self.current_assist_fire_factor,
                projectile_speed=float(entry.get("projectile_speed", 240)) * self.current_assist_proj_factor,
            )
            self.enemies.append(enemy)

        goal_x, goal_y, goal_w, goal_h = level["goal"]
        self.goal = Goal(pygame.Rect(int(goal_x), int(goal_y), int(goal_w), int(goal_h)), self.goal_frames)
        self.background_img = self._cached_background(level.get("background"))

        spawn_x, spawn_y = level["spawn"]
        self.player.spawn = pygame.Vector2((float(spawn_x), float(spawn_y)))
        self._apply_upgrades_to_player(heal_to_full=True)
        self.player.respawn(full_heal=True)

        self.projectiles.clear()
        self.collected = 0
        self.total_coins = len(self.coins)

        if reset_lives:
            self.lives = START_LIVES

        self.state = "playing"
        self._set_message(f"Level {level_idx + 1}: {self.level_name}", duration=1.3)

    def _draw_background(self):
        if self.background_img is not None:
            self.screen.blit(self.background_img, (0, 0))
            return

        self.screen.fill((117, 185, 232))
        pygame.draw.rect(self.screen, (166, 221, 255), (0, 90, WIDTH, HEIGHT - 90))
        pygame.draw.ellipse(self.screen, (238, 247, 255), (120, 70, 160, 60))
        pygame.draw.ellipse(self.screen, (238, 247, 255), (500, 55, 210, 70))

    def _draw_world(self):
        for tile in self.solids:
            if tile.width == TILE and tile.height == TILE:
                self.screen.blit(self.tile_img, tile.topleft)
                continue
            for y in range(tile.top, tile.bottom, TILE):
                for x in range(tile.left, tile.right, TILE):
                    self.screen.blit(self.tile_img, (x, y))

        for checkpoint in self.checkpoints:
            checkpoint.draw(self.screen)

        for coin in self.coins:
            coin.draw(self.screen)

        for enemy in self.enemies:
            enemy.draw(self.screen)

        for projectile in self.projectiles:
            projectile.draw(self.screen)

        if self.goal is not None:
            self.goal.draw(self.screen)

        self.player.draw(self.screen)

        attack_rect = self.player.attack_rect()
        if attack_rect is not None:
            overlay = pygame.Surface((attack_rect.width, attack_rect.height), pygame.SRCALPHA)
            overlay.fill((255, 230, 120, 70))
            self.screen.blit(overlay, attack_rect.topleft)

    def _draw_play_ui(self):
        enemies_left = sum(1 for enemy in self.enemies if enemy.alive)
        hud = self.font.render(
            (
                f"L{self.current_level_idx + 1}/{len(self.levels)} {self.level_name} [{self.level_kind.upper()}]  "
                f"Coins: {self.collected}/{self.total_coins}  Enemies: {enemies_left}  "
                f"HP: {self.player.health}/{self.player.max_health}  Lives: {self.lives}  "
                f"Bank: {self.bank_coins}  Assist: {self.current_assist_level}"
            ),
            True,
            (10, 20, 30),
        )
        self.screen.blit(hud, (14, 10))

        attack_ready = "Ready" if self.player.attack_cooldown <= 0 else f"{self.player.attack_cooldown:.1f}s"
        hint = self.small_font.render(
            f"Attack [J/F/K]: {attack_ready}  Time: {format_clock(self.play_clock_seconds)}",
            True,
            (26, 40, 52),
        )
        self.screen.blit(hint, (14, 38))

        if self.message_timer > 0 and self.message:
            msg = self.small_font.render(self.message, True, (245, 245, 245))
            bg = msg.get_rect(center=(WIDTH // 2, HEIGHT - 24)).inflate(18, 8)
            pygame.draw.rect(self.screen, (20, 28, 38), bg, border_radius=8)
            self.screen.blit(msg, msg.get_rect(center=bg.center))

        if self.state == "level_clear":
            msg = self.big_font.render("Level Clear!", True, (26, 61, 30))
            tip = self.font.render("Press Enter/N for shop and next stage", True, (26, 61, 30))
            self.screen.blit(msg, msg.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 30)))
            self.screen.blit(tip, tip.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 20)))
        elif self.state == "victory":
            msg = self.big_font.render("Campaign Complete", True, (26, 61, 30))
            tip = self.font.render("Press M for map or R to replay", True, (26, 61, 30))
            self.screen.blit(msg, msg.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 30)))
            self.screen.blit(tip, tip.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 20)))
        elif self.state == "game_over":
            msg = self.big_font.render("Game Over", True, (92, 28, 28))
            tip = self.font.render("Press R to restart from stage 1 or M for map", True, (92, 28, 28))
            self.screen.blit(msg, msg.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 30)))
            self.screen.blit(tip, tip.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 20)))

    def _draw_map(self):
        self.screen.fill((19, 28, 41))
        pygame.draw.rect(self.screen, (30, 44, 62), (0, 0, WIDTH, HEIGHT // 3))

        title = self.big_font.render("Campaign Map", True, (232, 244, 251))
        subtitle = self.font.render(
            "12-stage arc target: ~30-45 minute first clear", True, (184, 208, 223)
        )
        stats = self.small_font.render(
            f"Unlocked: {self.unlocked_level_count}/{len(self.levels)}   Bank: {self.bank_coins}   Time: {format_clock(self.play_clock_seconds)}",
            True,
            (184, 208, 223),
        )

        self.screen.blit(title, (30, 24))
        self.screen.blit(subtitle, (30, 78))
        self.screen.blit(stats, (30, 108))

        y = 150
        for idx, level in enumerate(self.levels):
            locked = idx >= self.unlocked_level_count
            selected = idx == self.selected_level_idx
            completed = (idx + 1) in self.completed_levels
            kind = str(level.get("kind", "normal")).upper()

            prefix = "[LOCK]" if locked else ("[DONE]" if completed else "[OPEN]")
            label = f"{idx + 1:02d}. {level['name']} ({kind})"
            text_color = (120, 138, 152) if locked else ((130, 235, 157) if completed else (231, 236, 241))

            if selected:
                pygame.draw.rect(self.screen, (57, 88, 120), (28, y - 3, WIDTH - 56, 28), border_radius=6)

            line = self.small_font.render(f"{prefix} {label}", True, text_color)
            self.screen.blit(line, (38, y))
            y += 30

        hints = [
            "Map controls: Up/Down select stage, Enter start selected stage",
            "C starts highest unlocked stage, R restarts run from stage 1",
            "Shop upgrades persist in save. Press X to wipe save progress.",
        ]
        y = HEIGHT - 78
        for hint in hints:
            line = self.small_font.render(hint, True, (176, 194, 209))
            self.screen.blit(line, (30, y))
            y += 24

        if self.message_timer > 0 and self.message:
            msg = self.small_font.render(self.message, True, (245, 245, 245))
            bg = msg.get_rect(center=(WIDTH // 2, HEIGHT - 16)).inflate(18, 8)
            pygame.draw.rect(self.screen, (20, 28, 38), bg, border_radius=8)
            self.screen.blit(msg, msg.get_rect(center=bg.center))

    def _draw_shop(self):
        self.screen.fill((18, 22, 28))
        panel = pygame.Rect(80, 56, WIDTH - 160, HEIGHT - 112)
        pygame.draw.rect(self.screen, (34, 44, 56), panel, border_radius=12)
        pygame.draw.rect(self.screen, (64, 80, 97), panel, width=2, border_radius=12)

        title = self.big_font.render("Intermission Shop", True, (240, 246, 251))
        bank_text = self.font.render(f"Bank Coins: {self.bank_coins}", True, (214, 233, 244))
        self.screen.blit(title, (panel.left + 24, panel.top + 20))
        self.screen.blit(bank_text, (panel.left + 26, panel.top + 72))

        vitality_tier = self.upgrades["vitality"]
        blade_tier = self.upgrades["blade"]
        tempo_tier = self.upgrades["tempo"]

        options = [
            (
                "1",
                f"Vitality Tier {vitality_tier}/{UPGRADE_CAPS['vitality']} (+1 max HP)",
                self._upgrade_cost("vitality"),
                vitality_tier < UPGRADE_CAPS["vitality"],
            ),
            (
                "2",
                f"Blade Tier {blade_tier}/{UPGRADE_CAPS['blade']} (+1 attack damage)",
                self._upgrade_cost("blade"),
                blade_tier < UPGRADE_CAPS["blade"],
            ),
            (
                "3",
                f"Tempo Tier {tempo_tier}/{UPGRADE_CAPS['tempo']} (faster attack and movement)",
                self._upgrade_cost("tempo"),
                tempo_tier < UPGRADE_CAPS["tempo"],
            ),
            (
                "4",
                "Full heal",
                10,
                self.player.health < self.player.max_health,
            ),
            (
                "5",
                "+1 extra life (once per shop)",
                24,
                not self.shop_life_bought,
            ),
        ]

        y = panel.top + 120
        for key, label, cost, enabled in options:
            color = (220, 233, 242) if enabled else (132, 148, 160)
            state_text = f"[{key}] {label} - {cost} coins"
            line = self.small_font.render(state_text, True, color)
            self.screen.blit(line, (panel.left + 24, y))
            y += 34

        cont = self.small_font.render("Press Enter/N to continue to next stage", True, (205, 220, 231))
        self.screen.blit(cont, (panel.left + 24, panel.bottom - 72))

        if self.message_timer > 0 and self.message:
            msg = self.small_font.render(self.message, True, (245, 245, 245))
            bg = msg.get_rect(center=(WIDTH // 2, panel.bottom - 22)).inflate(18, 8)
            pygame.draw.rect(self.screen, (20, 28, 38), bg, border_radius=8)
            self.screen.blit(msg, msg.get_rect(center=bg.center))

    def _lose_life_and_respawn(self):
        level_key = self.current_level_idx + 1
        self.level_deaths[level_key] = self.level_deaths.get(level_key, 0) + 1

        new_assist = min(3, self.level_deaths[level_key] // 2)
        self._apply_live_assist_upgrade(new_assist)

        self.lives -= 1
        if self.lives <= 0:
            self.state = "game_over"
            return
        self.projectiles.clear()
        self.player.respawn(full_heal=True)
        self._set_message("Respawned at checkpoint", duration=1.2)

    def _hit_player(self, amount: int):
        if self.state != "playing":
            return
        if not self.player.take_damage(amount):
            return
        if self.player.health <= 0:
            self._lose_life_and_respawn()

    def _open_shop(self, next_level_idx: int):
        self.state = "shop"
        self.pending_next_level_idx = next_level_idx
        self.shop_life_bought = False
        self._set_message("Spend coins, then press Enter to continue", duration=1.8)

    def _goal_ready(self) -> bool:
        if self.collected < self.total_coins:
            return False
        if self.clear_enemies_required and any(enemy.alive for enemy in self.enemies):
            return False
        return True

    def _mark_level_complete(self):
        self.collected = self.total_coins
        self.completed_levels.add(self.current_level_idx + 1)

        reward = self.level_bonus_coins + max(0, self.lives - 1) * 2
        self.bank_coins += reward

        if self.current_level_idx + 1 < len(self.levels):
            unlock_target = self.current_level_idx + 2
            if unlock_target > self.unlocked_level_count:
                self.unlocked_level_count = min(len(self.levels), unlock_target)
            self.state = "level_clear"
            self.pending_next_level_idx = self.current_level_idx + 1
            self._set_message(f"Level reward: +{reward} coins", duration=1.8)
        else:
            self.state = "victory"
            self.pending_next_level_idx = None
            self._set_message(f"Campaign complete! Reward +{reward} coins", duration=2.2)
            if self.unlocked_level_count < len(self.levels):
                self.unlocked_level_count = len(self.levels)

        self._sync_save()

    def _start_selected_level(self):
        idx = self.selected_level_idx
        if idx < 0 or idx >= len(self.levels):
            return
        if idx >= self.unlocked_level_count:
            self._set_message("Stage locked")
            return
        self._load_level(idx, reset_lives=True)

    def _advance_from_clear(self):
        if self.pending_next_level_idx is None:
            self.state = "victory"
            return
        self._open_shop(self.pending_next_level_idx)

    def _restart_campaign(self):
        self.lives = START_LIVES
        self.selected_level_idx = 0
        self._load_level(0, reset_lives=True)

    def _continue_from_best(self):
        idx = min(self.unlocked_level_count - 1, len(self.levels) - 1)
        self._load_level(idx, reset_lives=True)

    def _jump_map_cursor(self, delta: int):
        self.selected_level_idx = max(0, min(len(self.levels) - 1, self.selected_level_idx + delta))

    def _buy_shop_option(self, slot: int):
        if self.state != "shop":
            return

        if slot in (1, 2, 3):
            key = "vitality" if slot == 1 else ("blade" if slot == 2 else "tempo")
            tier = self.upgrades[key]
            if tier >= UPGRADE_CAPS[key]:
                self._set_message(f"{key.title()} already maxed")
                return
            cost = self._upgrade_cost(key)
            if self.bank_coins < cost:
                self._set_message("Not enough coins")
                return
            self.bank_coins -= cost
            self.upgrades[key] = tier + 1
            self._apply_upgrades_to_player(heal_to_full=False)
            self._sync_save()
            self._set_message(f"Bought {key.title()} tier {self.upgrades[key]}")
            return

        if slot == 4:
            cost = 10
            if self.player.health >= self.player.max_health:
                self._set_message("Already full health")
                return
            if self.bank_coins < cost:
                self._set_message("Not enough coins")
                return
            self.bank_coins -= cost
            self.player.health = self.player.max_health
            self._sync_save()
            self._set_message("Healed to full")
            return

        if slot == 5:
            cost = 24
            if self.shop_life_bought:
                self._set_message("Extra life already bought this shop")
                return
            if self.bank_coins < cost:
                self._set_message("Not enough coins")
                return
            self.bank_coins -= cost
            self.lives += 1
            self.shop_life_bought = True
            self._sync_save()
            self._set_message("Extra life purchased")

    def _open_map(self):
        self.state = "map"
        self.selected_level_idx = max(0, min(self.selected_level_idx, self.unlocked_level_count - 1))
        self.pending_next_level_idx = None

    def _wipe_save(self):
        self.unlocked_level_count = 1
        self.completed_levels.clear()
        self.bank_coins = 0
        self.upgrades = {"vitality": 0, "blade": 0, "tempo": 0}
        self.selected_level_idx = 0
        self.play_clock_seconds = 0.0
        self.lives = START_LIVES
        self._apply_upgrades_to_player(heal_to_full=True)
        self._sync_save()
        self._set_message("Save reset")

    def _update_play(self, dt: float, move: float, jump_pressed: bool, attack_pressed: bool):
        self.player.update(dt, move, jump_pressed, attack_pressed, self.solids)

        if self.player.rect.top > HEIGHT + 100:
            self._lose_life_and_respawn()
            return

        attack_rect = self.player.attack_rect()
        for enemy in self.enemies:
            spawned = enemy.update(dt, self.player.rect)
            self.projectiles.extend(spawned)

            if enemy.alive and attack_rect is not None and attack_rect.colliderect(enemy.rect):
                enemy.apply_attack(self.player.attack_id, self.player.attack_damage)
            if enemy.alive and self.player.rect.colliderect(enemy.rect):
                self._hit_player(enemy.touch_damage)

        self.enemies = [enemy for enemy in self.enemies if enemy.alive]

        for projectile in self.projectiles:
            projectile.update(dt, self.solids)
            if projectile.alive and projectile.rect.colliderect(self.player.rect):
                self._hit_player(projectile.damage)
                projectile.alive = False
        self.projectiles = [projectile for projectile in self.projectiles if projectile.alive]

        if self.goal is not None:
            self.goal.update(dt)

        remaining: list[Coin] = []
        for coin in self.coins:
            coin.update(dt)
            if self.player.rect.colliderect(coin.rect):
                self.collected += 1
                self.bank_coins += 1
            else:
                remaining.append(coin)
        self.coins = remaining

        for idx, checkpoint in enumerate(self.checkpoints):
            if not checkpoint.active and self.player.rect.colliderect(checkpoint.rect):
                self._activate_checkpoint(idx)

        if self.goal is not None and self.player.rect.colliderect(self.goal.rect):
            if self._goal_ready():
                self._mark_level_complete()
            else:
                if self.collected < self.total_coins:
                    self._set_message("Collect all coins to unlock the goal", duration=1.2)
                elif self.clear_enemies_required:
                    self._set_message("Defeat all enemies to unlock the goal", duration=1.2)

    def _update(self, dt: float, move: float, jump_pressed: bool, attack_pressed: bool):
        self._tick_message(dt)
        if self.state == "playing":
            self.play_clock_seconds += dt
            self._update_play(dt, move, jump_pressed, attack_pressed)

    def run(self):
        running = True
        while running:
            dt = self.clock.tick(FPS) / 1000.0
            move = 0.0
            jump_pressed = False
            attack_pressed = False

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_m:
                        self._open_map()

                    if self.state == "map":
                        if event.key in (pygame.K_UP, pygame.K_w):
                            self._jump_map_cursor(-1)
                        elif event.key in (pygame.K_DOWN, pygame.K_s):
                            self._jump_map_cursor(1)
                        elif event.key in (pygame.K_RETURN, pygame.K_n):
                            self._start_selected_level()
                        elif event.key == pygame.K_c:
                            self._continue_from_best()
                        elif event.key == pygame.K_r:
                            self._restart_campaign()
                        elif event.key == pygame.K_x:
                            self._wipe_save()

                    elif self.state == "shop":
                        if event.key in (pygame.K_1, pygame.K_KP1):
                            self._buy_shop_option(1)
                        elif event.key in (pygame.K_2, pygame.K_KP2):
                            self._buy_shop_option(2)
                        elif event.key in (pygame.K_3, pygame.K_KP3):
                            self._buy_shop_option(3)
                        elif event.key in (pygame.K_4, pygame.K_KP4):
                            self._buy_shop_option(4)
                        elif event.key in (pygame.K_5, pygame.K_KP5):
                            self._buy_shop_option(5)
                        elif event.key in (pygame.K_RETURN, pygame.K_n):
                            if self.pending_next_level_idx is not None:
                                self._load_level(self.pending_next_level_idx, reset_lives=False)

                    else:
                        if event.key == pygame.K_r:
                            self._restart_campaign()
                        if event.key == pygame.K_c:
                            self._continue_from_best()

                        if event.key in (pygame.K_SPACE, pygame.K_w, pygame.K_UP):
                            jump_pressed = True
                        if event.key in (pygame.K_j, pygame.K_f, pygame.K_k):
                            attack_pressed = True

                        if self.state == "level_clear" and event.key in (pygame.K_RETURN, pygame.K_n):
                            self._advance_from_clear()

                        if self.state in ("game_over", "victory") and event.key == pygame.K_m:
                            self._open_map()

            keys = pygame.key.get_pressed()
            if self.state == "playing":
                if keys[pygame.K_a] or keys[pygame.K_LEFT]:
                    move -= 1.0
                if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
                    move += 1.0

            self._update(dt, move, jump_pressed, attack_pressed)

            if self.state == "map":
                self._draw_map()
            elif self.state == "shop":
                self._draw_shop()
            else:
                self._draw_background()
                self._draw_world()
                self._draw_play_ui()

            pygame.display.flip()

        self._sync_save()
        pygame.quit()


if __name__ == "__main__":
    os.environ.setdefault("SDL_VIDEO_CENTERED", "1")
    Game().run()
