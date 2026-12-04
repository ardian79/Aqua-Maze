import math
import random
from settings import GRID_COLS, GRID_ROWS, TILE_SIZE, FPS

DIRS = {"right": (1, 0), "left": (-1, 0), "up": (0, -1), "down": (0, 1)}
VEC_TO_NAME = {v: k for k, v in DIRS.items()}


def _step_to_target(ent, speed):
    tx, ty = ent.maze.grid_to_pixel(ent.target_col, ent.target_row)
    dist = math.hypot(tx - ent.x, ty - ent.y)
    if dist > speed:
        ent.x += (tx - ent.x) / dist * speed
        ent.y += (ty - ent.y) / dist * speed
        return False

    ent.x, ent.y = tx, ty
    ent.col, ent.row = ent.target_col, ent.target_row
    if ent.row == 10 and not 0 <= ent.col < GRID_COLS:
        ent.col = GRID_COLS - 1 if ent.col < 0 else 0
        ent.x, ent.y = ent.maze.grid_to_pixel(ent.col, ent.row)
    return True


class Player:
    def __init__(self, maze):
        self.maze = maze
        self.base_speed = 3.0 * (TILE_SIZE / 30)
        self.lives = 3
        self.reset_position()
        self.reset_status()

    def reset_position(self):
        self.col, self.row = self.maze.player_spawn
        self.x, self.y = self.maze.grid_to_pixel(self.col, self.row)
        self.target_col, self.target_row = self.col, self.row
        self.dir = self.next_dir = (0, 0)
        self.facing = "right"

    def reset_status(self):
        self.shield_timer = self.slow_timer = self.invuln_timer = 0

    def set_direction(self, vec):
        self.next_dir = vec
        if self.dir != (0, 0) and vec == (-self.dir[0], -self.dir[1]):
            self.dir = vec
            self.facing = VEC_TO_NAME[vec]
            self.col, self.row, self.target_col, self.target_row = (
                self.target_col, self.target_row, self.col, self.row
            )

    @property
    def current_speed(self):
        if self.slow_timer > 0:
            return self.base_speed * 0.5
        return self.base_speed * 1.1 if self.shield_timer > 0 else self.base_speed

    @property
    def visual_mode(self):
        if self.shield_timer > 0:
            return "shield"
        return "slow" if self.slow_timer > 0 else "normal"

    def activate_shield(self, seconds=6):
        self.shield_timer = int(seconds * FPS)
        self.slow_timer = 0

    def apply_slow(self, seconds=3):
        if self.shield_timer <= 0:
            self.slow_timer = int(seconds * FPS)

    def update(self):
        self.shield_timer = max(0, self.shield_timer - 1)
        self.slow_timer = max(0, self.slow_timer - 1)
        self.invuln_timer = max(0, self.invuln_timer - 1)

        if not _step_to_target(self, self.current_speed):
            return

        if self.next_dir != (0, 0) and not self.maze.is_wall(
            self.col + self.next_dir[0], self.row + self.next_dir[1]
        ):
            self.dir = self.next_dir
            self.facing = VEC_TO_NAME[self.dir]

        nc, nr = self.col + self.dir[0], self.row + self.dir[1]
        if self.dir != (0, 0) and not self.maze.is_wall(nc, nr):
            self.target_col, self.target_row = nc, nr
        else:
            self.target_col, self.target_row = self.col, self.row

    def draw(self, screen, assets):
        if self.invuln_timer > 0 and (self.invuln_timer // 6) % 2 == 0:
            return
        sprite = assets.fish[self.visual_mode][self.facing]
        screen.blit(sprite, sprite.get_rect(center=(int(self.x), int(self.y))))


class Jellyfish:
    def __init__(self, maze, spawn_pos, ai_type, base_speed, release_delay=0):
        self.maze = maze
        self.spawn_pos = spawn_pos
        self.ai_type = ai_type
        self.base_speed = base_speed
        self.initial_delay = release_delay
        self.anim_tick = random.randint(0, 30)
        self.reset()

    def reset(self, extra_delay=None):
        self.col, self.row = self.spawn_pos
        self.x, self.y = self.maze.grid_to_pixel(self.col, self.row)
        self.target_col, self.target_row = self.col, self.row
        self.dir = (0, 0)
        self.wait_timer = int((self.initial_delay if extra_delay is None else extra_delay) * FPS)

    def _choose_direction(self, player, scared):
        in_house = (self.row == 10 and 11 <= self.col <= 17) or (self.col, self.row) == (14, 9)
        possible = [
            d for d in DIRS.values()
            if (in_house or (self.col + d[0], self.row + d[1]) != (14, 9))
            and not self.maze.is_wall(self.col + d[0], self.row + d[1])
        ]
        if not possible:
            return (0, 0)

        reverse = (-self.dir[0], -self.dir[1])
        choices = [d for d in possible if d != reverse] or possible

        if in_house:
            goal = (14, 8)
        elif scared or self.ai_type == "purple":
            return random.choice(choices)
        elif self.ai_type == "red" or math.hypot(player.col - self.col, player.row - self.row) > 6:
            goal = (player.col, player.row)
        else:
            goal = (1, GRID_ROWS - 2)

        return min(choices, key=lambda d: math.hypot(self.col + d[0] - goal[0], self.row + d[1] - goal[1]))

    def update(self, player):
        self.anim_tick += 1
        if self.wait_timer > 0:
            self.wait_timer -= 1
            return

        scared = player.shield_timer > 0
        speed = self.base_speed * (0.65 if scared else 1.0)
        if _step_to_target(self, speed):
            self.dir = self._choose_direction(player, scared)
            self.target_col = self.col + self.dir[0]
            self.target_row = self.row + self.dir[1]

    def draw(self, screen, assets, scared=False):
        sprite = assets.jellyfish["scared" if scared else self.ai_type][(self.anim_tick // 14) % 2]
        screen.blit(sprite, sprite.get_rect(center=(int(self.x), int(self.y))))
