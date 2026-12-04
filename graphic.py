import os
import pygame
import generator
from settings import TILE_SIZE, MAZE_OFFSET_X, MAZE_OFFSET_Y, SCREEN_WIDTH, SCREEN_HEIGHT, ZONES

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CAIRO_DIR = os.path.join(BASE_DIR, "assets", "cairo")
EXTERNAL_DIR = os.path.join(BASE_DIR, "assets", "external")


class AssetManager:
    def __init__(self):
        if not os.path.exists(os.path.join(CAIRO_DIR, "spotlight.png")):
            generator.generate_all()

        fish_size = (TILE_SIZE + 6, TILE_SIZE + 6)
        self.fish = {}
        for mode, fname in (("normal", "fish.png"), ("shield", "fish_shield.png"), ("slow", "fish_slow.png")):
            base = self._load(fname, fish_size)
            self.fish[mode] = {
                "right": base,
                "left": pygame.transform.flip(base, True, False),
                "up": pygame.transform.rotate(base, 90),
                "down": pygame.transform.rotate(base, -90),
            }

        jelly_size = (TILE_SIZE + 4, TILE_SIZE + 4)
        self.jellyfish = {
            t: [self._load(f"jelly_{t}_1.png", jelly_size), self._load(f"jelly_{t}_2.png", jelly_size)]
            for t in ("red", "purple", "orange", "scared")
        }

        self.life_icon = self._load("fish.png", (28, 28))
        self.plankton = self._load("plankton.png", (24, 24))
        self.microplastic = self._load("microplastic.png", (32, 32))
        self.bubble = self._load("bubble.png", (38, 38))
        self.walls = {lvl: self._load(f"wall_level_{lvl}.png", (TILE_SIZE, TILE_SIZE)) for lvl in ZONES}

        # Crop only the radial gradient core so 1080p spotlight stays fast at 60 FPS
        raw_sp = self._load("spotlight.png")
        sw, sh = raw_sp.get_size()
        crop = min(sw, sh, 500)
        sp_crop = raw_sp.subsurface((sw - crop) // 2, (sh - crop) // 2, crop, crop)
        sp_size = int(crop * TILE_SIZE / 30)
        self.spotlight = pygame.transform.smoothscale(sp_crop, (sp_size, sp_size)).convert_alpha()

        self.legend_icons = {
            k: self._load(f, (46, 46))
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
        full_size = (SCREEN_WIDTH, SCREEN_HEIGHT)

        def find_bg(stem):
            for ext in (".png", ".jpg", ".jpeg"):
                path = os.path.join(EXTERNAL_DIR, f"{stem}{ext}")
                if os.path.exists(path):
                    img = pygame.image.load(path).convert()
                    return img if img.get_size() == full_size else pygame.transform.smoothscale(img, full_size)
            return None

        self.menu_background = find_bg("background-menu")
        self.sea_background = find_bg("background-gameplay")
        return {lvl: find_bg(f"bg_{lvl}") or self.sea_background for lvl in ZONES}

    def build_maze_surface(self, maze, level):
        surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT)).convert()
        bg_img = self.backgrounds.get(level)
        if bg_img is not None:
            surface.blit(bg_img, (0, 0))
        else:
            surface.fill(ZONES[level]["bg_color"])

        wall_img = self.walls[level]
        for r, row in enumerate(maze.grid):
            for c, cell in enumerate(row):
                if cell == "#":
                    surface.blit(wall_img, (MAZE_OFFSET_X + c * TILE_SIZE, MAZE_OFFSET_Y + r * TILE_SIZE))
        return surface
