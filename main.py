import os
import sys
import math
import random
import pygame
from settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, HUD_HEIGHT, TILE_SIZE, FPS, TITLE,
    WHITE, BLACK, CYAN, YELLOW, RED, GREEN, ZONES, EDU_FACTS,
)
from maze import Maze
from graphic import AssetManager
from entities import Player, Jellyfish, DIRS

AI_CONFIGS = (("red", 0.3), ("purple", 2.0), ("orange", 3.8))
CONFIRM_KEYS = (pygame.K_RETURN, pygame.K_SPACE)
MENU_OPTIONS = ("Mulai", "Cara Main", "Keluar")
PAUSE_OPTIONS = ("Lanjutkan", "Menu", "Keluar")
KEY_DIRS = {
    pygame.K_RIGHT: DIRS["right"], pygame.K_d: DIRS["right"],
    pygame.K_LEFT: DIRS["left"], pygame.K_a: DIRS["left"],
    pygame.K_UP: DIRS["up"], pygame.K_w: DIRS["up"],
    pygame.K_DOWN: DIRS["down"], pygame.K_s: DIRS["down"],
}
JOY_DPAD = {11: DIRS["up"], 12: DIRS["down"], 13: DIRS["left"], 14: DIRS["right"]}
LEGEND_ITEMS = (
    ("fish", "Ikan Karang (Pemain)", "Gunakan Panah atau WASD untuk bergerak di labirin."),
    ("plankton", "Plankton (+10 Poin)", "Makanan alami ikan yang harus dihabiskan untuk naik level."),
    ("microplastic", "Mikroplastik (-15 Poin)", "Sampah plastik berbahaya yang bikin ikan melambat 3 detik."),
    ("bubble", "Gelembung Filter (Power-Up)", "Aktifkan Bubble Guard untuk menyapu plastik dan usir ubur-ubur."),
    ("jelly", "Ubur-ubur Beracun (Musuh)", "Hindari sengatannya (Merah: Kejar, Ungu: Acak, Oranye: Jaga)."),
)


def draw_wrapped_text(surface, text, font, color, rect, line_spacing=6):
    lines, line = [], ""
    for word in text.split(" "):
        test = f"{line} {word}".strip()
        if font.size(test)[0] <= rect.width:
            line = test
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)

    y = rect.top
    for ln in lines:
        rendered = font.render(ln, True, color)
        surface.blit(rendered, rendered.get_rect(centerx=rect.centerx, top=y))
        y += font.get_height() + line_spacing


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode(
            (SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN | pygame.SCALED, vsync=1
        )
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()

        self.font_title = pygame.font.SysFont("segoeui", 66, bold=True)
        self.font_large = pygame.font.SysFont("segoeui", 40, bold=True)
        self.font_med = pygame.font.SysFont("segoeui", 28, bold=True)
        self.font_small = pygame.font.SysFont("segoeui", 22)
        self.title_surf = self._build_title_surface()

        self.assets = AssetManager()
        # Use surface-level alpha on opaque convert() surfaces for fast 1080p blitting
        self.dim_overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT)).convert()
        self.dim_overlay.fill((5, 10, 20))
        self.dim_overlay.set_alpha(190)

        self.spotlight_shade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT)).convert()
        self.spotlight_shade.fill((3, 8, 23))
        self.spotlight_shade.set_alpha(242)

        self.dark_overlays = {}
        for lvl, z in ZONES.items():
            if not z["spotlight"] and z["darkness"] > 0:
                surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT - HUD_HEIGHT)).convert()
                surf.fill((4, 12, 30))
                surf.set_alpha(z["darkness"])
                self.dark_overlays[lvl] = surf

        self.state = "MENU"
        self.menu_idx = {"MENU": 0, "PAUSED": 0}
        self.menu_rects = {
            "MENU": [pygame.Rect((SCREEN_WIDTH - 380) // 2, 420 + i * 108, 380, 82) for i in range(len(MENU_OPTIONS))],
            "PAUSED": [pygame.Rect((SCREEN_WIDTH - 360) // 2, 435 + i * 100, 360, 78) for i in range(len(PAUSE_OPTIONS))],
        }
        self.pause_btn = pygame.Rect(SCREEN_WIDTH - 68, 14, 48, 48)
        self.back_btn = pygame.Rect((SCREEN_WIDTH - 300) // 2, 845, 300, 76)
        end_btns = (
            ("Main Lagi", pygame.Rect(SCREEN_WIDTH // 2 - 310, 702, 290, 74)),
            ("Menu", pygame.Rect(SCREEN_WIDTH // 2 + 20, 702, 290, 74)),
        )
        self.overlay_btns = {
            "LEVEL_CLEAR": (("Lanjut", pygame.Rect((SCREEN_WIDTH - 320) // 2, 702, 320, 74)),),
            "GAME_OVER": end_btns,
            "WIN": end_btns,
        }
        self.level = 1
        self.score = 0
        self.current_fact = random.choice(EDU_FACTS)
        self.tick = 0
        self.maze = self.maze_surface = self.player = None
        self.enemies = []
        self.bgm_tracks = self._load_bgm()
        self._bgm_state = "stop"
        self.joysticks = {}
        for i in range(pygame.joystick.get_count()):
            joy = pygame.joystick.Joystick(i)
            self.joysticks[joy.get_instance_id()] = joy
        self._stick_dir = (0, 0)

    def _blit_text(self, text, font, color, shadow=0, **pos):
        surf = font.render(text, True, color)
        rect = surf.get_rect(**pos)
        if shadow:
            self.screen.blit(font.render(text, True, (8, 35, 65)), rect.move(shadow, shadow))
        self.screen.blit(surf, rect)

    def _load_bgm(self):
        music_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "music")
        tracks = {}
        for key, fname in (("gameplay", "backsound-gameplay.mp3"), ("win", "backsound-menang.mp3")):
            path = os.path.join(music_dir, fname)
            if os.path.exists(path):
                tracks[key] = path
            else:
                print(f"[BGM] File tidak ditemukan: {path}")
        if tracks:
            try:
                if not pygame.mixer.get_init():
                    pygame.mixer.init()
                pygame.mixer.music.set_volume(0.6)
            except pygame.error as err:
                print(f"[BGM] Gagal inisialisasi audio: {err}")
                return {}
        return tracks

    def _sync_bgm(self):
        if not self.bgm_tracks:
            return
        if self.state == "PLAYING":
            target = "gameplay"
        elif self.state == "PAUSED":
            target = "pause"
        elif self.state in ("LEVEL_CLEAR", "WIN"):
            target = "win"
        else:
            target = "stop"

        if target == self._bgm_state:
            return
        if target == "pause":
            pygame.mixer.music.pause()
        elif target == "gameplay" and self._bgm_state == "pause":
            pygame.mixer.music.unpause()
        elif target in self.bgm_tracks:
            try:
                pygame.mixer.music.load(self.bgm_tracks[target])
                pygame.mixer.music.play(-1 if target == "gameplay" else 0)
            except pygame.error as err:
                print(f"[BGM] Gagal memutar {self.bgm_tracks[target]}: {err}")
        else:
            pygame.mixer.music.stop()
        self._bgm_state = target

    def _quit(self):
        pygame.quit()
        sys.exit()

    def start_new_game(self, level=1):
        self.score = 0
        self.load_level(level)
        self.state = "PLAYING"

    def load_level(self, level):
        self.level = level
        self.maze = Maze(level)
        self.maze_surface = self.assets.build_maze_surface(self.maze, level)
        self.player = Player(self.maze)

        speed = ZONES[level]["enemy_speed"] * (TILE_SIZE / 30)
        self.enemies = []
        for i, spawn in enumerate(self.maze.enemy_spawns):
            ai_type, delay = AI_CONFIGS[i % len(AI_CONFIGS)]
            self.enemies.append(Jellyfish(self.maze, spawn, ai_type, speed, delay))

    def _select_option(self, state, idx):
        if state == "MENU":
            if idx == 0:
                self.start_new_game()
            elif idx == 1:
                self.state = "HOW_TO_PLAY"
            else:
                self._quit()
        elif idx == 0:
            self.state = "PLAYING"
        elif idx == 1:
            self.state = "MENU"
        else:
            self._quit()

    def _on_dir(self, vec):
        if self.state in self.menu_rects and vec[1] != 0:
            count = len(self.menu_rects[self.state])
            self.menu_idx[self.state] = (self.menu_idx[self.state] + vec[1]) % count
        elif self.state == "PLAYING":
            self.player.set_direction(vec)

    def _on_confirm(self):
        if self.state in self.menu_rects:
            self._select_option(self.state, self.menu_idx[self.state])
        elif self.state == "HOW_TO_PLAY":
            self.state = "MENU"
        elif self.state == "LEVEL_CLEAR":
            self.load_level(self.level + 1)
            self.state = "PLAYING"
        elif self.state in ("GAME_OVER", "WIN"):
            self.start_new_game(self.level if self.state == "GAME_OVER" else 1)

    def _on_back(self, allow_quit=False):
        if self.state == "PAUSED":
            self.state = "PLAYING"
        elif self.state in ("HOW_TO_PLAY", "GAME_OVER", "WIN", "LEVEL_CLEAR"):
            self.state = "MENU"
        elif allow_quit and self.state == "MENU":
            self._quit()

    def _toggle_pause(self):
        if self.state == "PLAYING":
            self.menu_idx["PAUSED"] = 0
            self.state = "PAUSED"
        elif self.state == "PAUSED":
            self.state = "PLAYING"

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._quit()
            elif event.type == pygame.JOYDEVICEADDED:
                joy = pygame.joystick.Joystick(event.device_index)
                self.joysticks[joy.get_instance_id()] = joy
            elif event.type == pygame.JOYDEVICEREMOVED:
                self.joysticks.pop(event.instance_id, None)
            elif event.type == pygame.JOYHATMOTION:
                hx, hy = event.value
                if hx:
                    self._on_dir((hx, 0))
                elif hy:
                    self._on_dir((0, -hy))
            elif event.type == pygame.JOYAXISMOTION and event.axis in (0, 1):
                joy = self.joysticks.get(event.instance_id)
                if joy and joy.get_numaxes() >= 2:
                    ax, ay = joy.get_axis(0), joy.get_axis(1)
                    if max(abs(ax), abs(ay)) < 0.5:
                        vec = (0, 0)
                    elif abs(ax) >= abs(ay):
                        vec = (1 if ax > 0 else -1, 0)
                    else:
                        vec = (0, 1 if ay > 0 else -1)
                    if vec != self._stick_dir:
                        self._stick_dir = vec
                        if vec != (0, 0):
                            self._on_dir(vec)
            elif event.type == pygame.JOYBUTTONDOWN:
                if event.button == 0:
                    self._on_confirm()
                elif event.button == 1:
                    self._on_back()
                elif event.button in (6, 7, 9):
                    self._toggle_pause()
                elif event.button in JOY_DPAD:
                    self._on_dir(JOY_DPAD[event.button])
            elif event.type == pygame.MOUSEMOTION and self.state in self.menu_rects:
                for i, rect in enumerate(self.menu_rects[self.state]):
                    if rect.collidepoint(event.pos):
                        self.menu_idx[self.state] = i
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.state in ("PLAYING", "PAUSED") and self.pause_btn.collidepoint(event.pos):
                    self._toggle_pause()
                elif self.state == "HOW_TO_PLAY" and self.back_btn.collidepoint(event.pos):
                    self.state = "MENU"
                elif self.state in self.menu_rects:
                    for i, rect in enumerate(self.menu_rects[self.state]):
                        if rect.collidepoint(event.pos):
                            self._select_option(self.state, i)
                elif self.state in self.overlay_btns:
                    for label, rect in self.overlay_btns[self.state]:
                        if rect.collidepoint(event.pos):
                            if label == "Menu":
                                self.state = "MENU"
                            elif label == "Lanjut":
                                self.load_level(self.level + 1)
                                self.state = "PLAYING"
                            else:
                                self.start_new_game(self.level if self.state == "GAME_OVER" else 1)
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self._toggle_pause() if self.state in ("PLAYING", "PAUSED") else self._on_back(allow_quit=True)
                elif event.key in KEY_DIRS:
                    self._on_dir(KEY_DIRS[event.key])
                elif event.key in CONFIRM_KEYS:
                    self._on_confirm()
                elif self.state in ("GAME_OVER", "WIN") and event.key == pygame.K_r:
                    self._on_confirm()

    def update(self):
        self.tick += 1
        self._sync_bgm()
        if self.state != "PLAYING":
            return

        self.player.update()
        item = self.maze.eat_tile(*self.maze.pixel_to_grid(self.player.x, self.player.y))
        if item == "plankton":
            self.score += 10
        elif item == "microplastic":
            if self.player.shield_timer > 0:
                self.score += 15
            else:
                self.score = max(0, self.score - 15)
                self.player.apply_slow(seconds=3)
        elif item == "bubble":
            self.score += 50
            self.player.activate_shield(seconds=6)

        for enemy in self.enemies:
            enemy.update(self.player)
            if math.hypot(self.player.x - enemy.x, self.player.y - enemy.y) >= TILE_SIZE * 0.72:
                continue
            if self.player.shield_timer > 0:
                enemy.reset(extra_delay=2.5)
                self.score += 100
            elif self.player.invuln_timer == 0:
                self.player.lives -= 1
                if self.player.lives <= 0:
                    self.current_fact = random.choice(EDU_FACTS)
                    self.state = "GAME_OVER"
                    return
                self.player.reset_position()
                self.player.invuln_timer = int(1.8 * FPS)
                for e in self.enemies:
                    e.reset()
                return

        if self.maze.plankton_remaining <= 0:
            self.current_fact = random.choice(EDU_FACTS)
            self.state = "WIN" if self.level >= len(ZONES) else "LEVEL_CLEAR"

    def draw_hud(self):
        pygame.draw.rect(self.screen, BLACK, (0, 0, SCREEN_WIDTH, HUD_HEIGHT))
        pygame.draw.line(self.screen, (40, 120, 160), (0, HUD_HEIGHT - 1), (SCREEN_WIDTH, HUD_HEIGHT - 1), 2)

        self._blit_text(f"SKOR: {self.score}", self.font_med, YELLOW, topleft=(28, 6))
        for i in range(self.player.lives):
            self.screen.blit(self.assets.life_icon, (28 + i * 36, 42))

        self._blit_text(ZONES[self.level]["name"], self.font_med, CYAN, centerx=SCREEN_WIDTH // 2, top=6)
        self._blit_text(
            f"Sisa Plankton: {self.maze.plankton_remaining}",
            self.font_small, GREEN, centerx=SCREEN_WIDTH // 2, top=44,
        )

        if self.player.shield_timer > 0:
            self._blit_text(
                f"BUBBLE GUARD {self.player.shield_timer / FPS:.1f}s",
                self.font_med, CYAN, right=self.pause_btn.left - 22, centery=HUD_HEIGHT // 2,
            )
        elif self.player.slow_timer > 0:
            self._blit_text(
                f"PLASTIK! {self.player.slow_timer / FPS:.1f}s",
                self.font_med, RED, right=self.pause_btn.left - 22, centery=HUD_HEIGHT // 2,
            )

        hover = self.state == "PLAYING" and self.pause_btn.collidepoint(pygame.mouse.get_pos())
        fill = (28, 64, 98) if hover else (18, 36, 58)
        border = YELLOW if hover else (55, 145, 190)
        icon_color = YELLOW if hover else WHITE
        pygame.draw.rect(self.screen, fill, self.pause_btn, border_radius=12)
        pygame.draw.rect(self.screen, border, self.pause_btn, 2, border_radius=12)
        cx, cy = self.pause_btn.center
        pygame.draw.rect(self.screen, icon_color, (cx - 8, cy - 11, 5, 22), border_radius=2)
        pygame.draw.rect(self.screen, icon_color, (cx + 3, cy - 11, 5, 22), border_radius=2)

    def draw_gameplay(self):
        zone = ZONES[self.level]
        self.screen.blit(self.maze_surface, (0, 0))

        bob = math.sin(self.tick * 0.1) * 3
        items = {
            ".": (self.assets.plankton, 0),
            "x": (self.assets.microplastic, bob * 0.5),
            "o": (self.assets.bubble, bob),
        }
        for r, row in enumerate(self.maze.grid):
            for c, cell in enumerate(row):
                if cell in items:
                    img, offset = items[cell]
                    px, py = self.maze.grid_to_pixel(c, r)
                    self.screen.blit(img, img.get_rect(center=(px, int(py + offset))))

        scared = self.player.shield_timer > 0
        for enemy in self.enemies:
            enemy.draw(self.screen, self.assets, scared=scared)
        self.player.draw(self.screen, self.assets)

        if zone["spotlight"]:
            sp = self.assets.spotlight
            sw, sh = sp.get_size()
            sx, sy = int(self.player.x - sw // 2), int(self.player.y - sh // 2)
            self.screen.blit(sp, (sx, sy))
            shade = self.spotlight_shade
            if sy > HUD_HEIGHT:
                self.screen.blit(shade, (0, HUD_HEIGHT), (0, HUD_HEIGHT, SCREEN_WIDTH, sy - HUD_HEIGHT))
            if sy + sh < SCREEN_HEIGHT:
                self.screen.blit(shade, (0, sy + sh), (0, sy + sh, SCREEN_WIDTH, SCREEN_HEIGHT - (sy + sh)))
            top_y, bot_y = max(HUD_HEIGHT, sy), min(SCREEN_HEIGHT, sy + sh)
            if bot_y > top_y:
                if sx > 0:
                    self.screen.blit(shade, (0, top_y), (0, top_y, sx, bot_y - top_y))
                if sx + sw < SCREEN_WIDTH:
                    self.screen.blit(shade, (sx + sw, top_y), (sx + sw, top_y, SCREEN_WIDTH - (sx + sw), bot_y - top_y))
        elif self.level in self.dark_overlays:
            self.screen.blit(self.dark_overlays[self.level], (0, HUD_HEIGHT))

        self.draw_hud()

    def _draw_button(self, label, rect, active):
        fill = (18, 102, 162) if active else (12, 82, 134)
        border = (255, 210, 40) if active else (30, 195, 235)
        pygame.draw.rect(self.screen, fill, rect, border_radius=22)
        pygame.draw.rect(self.screen, border, rect, 5 if active else 3, border_radius=22)
        self._blit_text(label, self.font_large, (255, 215, 50) if active else WHITE, shadow=3, center=rect.center)

    def _build_title_surface(self):
        font = pygame.font.SysFont("segoeui", 86, bold=True)
        parts = (("AQUA ", (70, 225, 255)), ("MAZE", (255, 215, 65)))
        renders = [font.render(txt, True, col) for txt, col in parts]
        surf = pygame.Surface((sum(r.get_width() for r in renders) + 18, renders[0].get_height() + 18), pygame.SRCALPHA)
        x = 9
        for (txt, _), fg in zip(parts, renders):
            out = font.render(txt, True, (6, 30, 56))
            for ox, oy in ((-4, 0), (4, 0), (0, -4), (0, 4), (-3, -3), (3, -3), (-3, 3), (3, 3), (0, 7)):
                surf.blit(out, (x + ox, 6 + oy))
            surf.blit(fg, (x, 6))
            x += fg.get_width()
        return surf

    def draw_menu(self):
        if self.assets.menu_background is not None:
            self.screen.blit(self.assets.menu_background, (0, 0))
        else:
            self.screen.fill((10, 32, 58))

        self.screen.blit(self.title_surf, self.title_surf.get_rect(centerx=SCREEN_WIDTH // 2, top=170))
        self._blit_text("Petualangan Edukasi Ekosistem Bawah Laut", self.font_med, (215, 240, 252), shadow=2, centerx=SCREEN_WIDTH // 2, top=298)

        for i, (label, rect) in enumerate(zip(MENU_OPTIONS, self.menu_rects["MENU"])):
            self._draw_button(label, rect, i == self.menu_idx["MENU"])

    def draw_how_to_play(self):
        if self.assets.sea_background is not None:
            self.screen.blit(self.assets.sea_background, (0, 0))
        else:
            self.screen.fill((10, 32, 58))
        self._blit_text("CARA MAIN", self.font_title, WHITE, shadow=3, centerx=SCREEN_WIDTH // 2, top=64)
        self._blit_text("Petualangan Edukasi Ekosistem Bawah Laut", self.font_med, WHITE, shadow=2, centerx=SCREEN_WIDTH // 2, top=154)

        panel = pygame.Rect(420, 230, 1080, 560)
        pygame.draw.rect(self.screen, (10, 74, 132), panel, border_radius=24)
        pygame.draw.rect(self.screen, (50, 205, 245), panel, 4, border_radius=24)
        self._blit_text("PANDUAN BIOTA DAN RINTANGAN", self.font_med, YELLOW, centerx=panel.centerx, top=panel.top + 26)

        for i, (key, name, desc) in enumerate(LEGEND_ITEMS):
            y = panel.top + 96 + i * 88
            self.screen.blit(self.assets.legend_icons[key], (panel.left + 44, y + 8))
            self._blit_text(name, self.font_med, WHITE, topleft=(panel.left + 114, y))
            self._blit_text(desc, self.font_small, (205, 232, 250), topleft=(panel.left + 114, y + 36))

        self._draw_button("Kembali", self.back_btn, True)

    def draw_pause(self):
        self.screen.blit(self.dim_overlay, (0, 0))
        box = pygame.Rect((SCREEN_WIDTH - 600) // 2, 240, 600, 550)
        pygame.draw.rect(self.screen, (10, 74, 132), box, border_radius=24)
        pygame.draw.rect(self.screen, (50, 205, 245), box, 4, border_radius=24)
        self._blit_text("PAUSE", self.font_title, WHITE, centerx=box.centerx, top=box.top + 32)
        self._blit_text(f"Skor Saat Ini: {self.score}", self.font_med, (205, 232, 250), centerx=box.centerx, top=box.top + 124)
        for i, (label, rect) in enumerate(zip(PAUSE_OPTIONS, self.menu_rects["PAUSED"])):
            self._draw_button(label, rect, i == self.menu_idx["PAUSED"])

    def draw_overlay(self, heading, heading_color, subtext):
        self.screen.blit(self.dim_overlay, (0, 0))

        box = pygame.Rect((SCREEN_WIDTH - 860) // 2, 235, 860, 590)
        pygame.draw.rect(self.screen, (15, 40, 70), box, border_radius=24)
        pygame.draw.rect(self.screen, heading_color, box, 4, border_radius=24)

        self._blit_text(heading, self.font_title, heading_color, centerx=box.centerx, top=box.top + 36)
        self._blit_text(subtext, self.font_med, WHITE, centerx=box.centerx, top=box.top + 128)

        fact_box = pygame.Rect(box.left + 48, box.top + 195, box.width - 96, 230)
        pygame.draw.rect(self.screen, (10, 26, 48), fact_box, border_radius=14)
        pygame.draw.rect(self.screen, (60, 160, 210), fact_box, 2, border_radius=14)
        self._blit_text("POJOK EDUKASI LAUT", self.font_med, GREEN, centerx=fact_box.centerx, top=fact_box.top + 18)
        text_area = pygame.Rect(fact_box.left + 28, fact_box.top + 68, fact_box.width - 56, fact_box.height - 80)
        draw_wrapped_text(self.screen, self.current_fact, self.font_small, WHITE, text_area, line_spacing=8)

        mouse = pygame.mouse.get_pos()
        for label, rect in self.overlay_btns[self.state]:
            self._draw_button(label, rect, rect.collidepoint(mouse))

    def draw(self):
        if self.state == "MENU":
            self.draw_menu()
        elif self.state == "HOW_TO_PLAY":
            self.draw_how_to_play()
        else:
            self.draw_gameplay()
            if self.state == "PAUSED":
                self.draw_pause()
            elif self.state != "PLAYING":
                overlays = {
                    "LEVEL_CLEAR": (
                        f"LEVEL {self.level} SELESAI!", GREEN,
                        f"Skor: {self.score}  |  Bersiap menuju zona yang lebih dalam...",
                    ),
                    "GAME_OVER": (
                        "GAME OVER", RED,
                        f"Skor Akhir: {self.score}  |  Berhenti di Level {self.level}",
                    ),
                    "WIN": (
                        "SELAMAT! MENANG!", YELLOW,
                        f"Semua Zona Laut Terselesaikan! Skor Akhir: {self.score}",
                    ),
                }
                if self.state in overlays:
                    self.draw_overlay(*overlays[self.state])

        pygame.display.flip()

    def run(self):
        while True:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)

if __name__ == "__main__":
    Game().run()
