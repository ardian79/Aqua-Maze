import os
import pygame
import generator
from settings import TILE_SIZE, HUD_HEIGHT, SCREEN_WIDTH, SCREEN_HEIGHT, ZONES

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CAIRO_DIR = os.path.join(BASE_DIR, "assets", "cairo")
EXTERNAL_DIR = os.path.join(BASE_DIR, "assets", "external")


class AssetManager:
    def __init__(self):
        if not os.path.exists(os.path.join(CAIRO_DIR, "spotlight.png")):
            generate_assets.generate_all()

        fish_size = (TILE_SIZE + 4, TILE_SIZE + 4)
        self.fish = {}
        for mode, fname in (("normal", "fish.png"), ("shield", "fish_shield.png"), ("slow", "fish_slow.png")):
            base = self._load(fname, fish_size)
            self.fish[mode] = {
                "right": base,
                "left": pygame.transform.flip(base, True, False),
                "up": pygame.transform.rotate(base, 90),
                "down": pygame.transform.rotate(base, -90),
            }

        jelly_size = (TILE_SIZE + 2, TILE_SIZE + 2)
        self.jellyfish = {
            t: [self._load(f"jelly_{t}_1.png", jelly_size), self._load(f"jelly_{t}_2.png", jelly_size)]
            for t in ("red", "purple", "orange", "scared")
        }

        self.life_icon = self._load("fish.png", (24, 24))
        self.plankton = self._load("plankton.png", (16, 16))
        self.microplastic = self._load("microplastic.png", (22, 22))
        self.bubble = self._load("bubble.png", (26, 26))
        self.walls = {lvl: self._load(f"wall_level_{lvl}.png", (TILE_SIZE, TILE_SIZE)) for lvl in ZONES}
        self.spotlight = self._load("spotlight.png")
        self.legend_icons = {
            k: self._load(f, (34, 34))
            for k, f in (
                ("fish", "fish.png"),
                ("plankton", "plankton.png"),
                ("microplastic", "microplastic.png"),
                ("bubble", "bubble.png"),
                ("jelly", "jelly_red_1.png"),
            )
        }
        self.backgrounds = self._load_backgrounds()

    def _load(self, filename, size=None):
        img = pygame.image.load(os.path.join(CAIRO_DIR, filename)).convert_alpha()
        return pygame.transform.smoothscale(img, size) if size else img

    def _load_backgrounds(self):
        os.makedirs(EXTERNAL_DIR, exist_ok=True)
        play_size = (SCREEN_WIDTH, SCREEN_HEIGHT - HUD_HEIGHT)

        def find_bg(stem, size=play_size):
            for ext in (".png", ".jpg", ".jpeg"):
                path = os.path.join(EXTERNAL_DIR, f"{stem}{ext}")
                if os.path.exists(path):
                    return pygame.transform.smoothscale(pygame.image.load(path).convert(), size)
            return None

        self.menu_background = find_bg("background-menu", (SCREEN_WIDTH, SCREEN_HEIGHT))
        self.sea_background = find_bg("background-gameplay", (SCREEN_WIDTH, SCREEN_HEIGHT))
        fallback = find_bg("background-gameplay")
        return {lvl: find_bg(f"bg_{lvl}") or fallback for lvl in ZONES}

    def build_maze_surface(self, maze, level):
        surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        wall_img = self.walls[level]
        for r, row in enumerate(maze.grid):
            for c, cell in enumerate(row):
                if cell == "#":
                    surface.blit(wall_img, (c * TILE_SIZE, r * TILE_SIZE + HUD_HEIGHT))
        return surface
