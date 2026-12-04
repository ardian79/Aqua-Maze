TILE_SIZE = 44
GRID_COLS = 29
GRID_ROWS = 22
HUD_HEIGHT = 76

SCREEN_WIDTH = 1920
SCREEN_HEIGHT = 1080
MAZE_OFFSET_X = (SCREEN_WIDTH - GRID_COLS * TILE_SIZE) // 2
MAZE_OFFSET_Y = HUD_HEIGHT + (SCREEN_HEIGHT - HUD_HEIGHT - GRID_ROWS * TILE_SIZE) // 2
FPS = 60
TITLE = "Aqua Maze"

WHITE = (255, 255, 255)
BLACK = (10, 15, 25)
CYAN = (0, 220, 255)
YELLOW = (255, 220, 70)
RED = (255, 80, 90)
GREEN = (80, 240, 140)
GRAY = (180, 190, 200)


ZONES = {
    1: {
        "name": "Level 1: Zona Fotik (0 - 200 m)",
        "bg_color": (12, 48, 82),
        "wall_color": (0.15, 0.55, 0.72),
        "wall_border": (0.35, 0.85, 0.95),
        "darkness": 0,
        "spotlight": False,
        "enemy_speed": 2.0,
    },
    2: {
        "name": "Level 2: Zona Twilight (200 - 1.000 m)",
        "bg_color": (8, 26, 54),
        "wall_color": (0.18, 0.35, 0.65),
        "wall_border": (0.45, 0.65, 1.0),
        "darkness": 80,
        "spotlight": False,
        "enemy_speed": 2.4,
    },
    3: {
        "name": "Level 3: Zona Abisal (> 1.000 m)",
        "bg_color": (4, 10, 24),
        "wall_color": (0.28, 0.18, 0.55),
        "wall_border": (0.65, 0.45, 1.0),
        "darkness": 200,
        "spotlight": True,
        "enemy_speed": 2.7,
    },
}

EDU_FACTS = [
    "Tahukah kamu? Ikan sering salah mengira mikroplastik sebagai plankton karena ukurannya yang sangat mirip.",
    "Tahukah kamu? Zona Fotik (0-200 m) adalah rumah bagi 90% biota laut karena masih mendapat sinar matahari penuh.",
    "Tahukah kamu? Di Zona Twilight (200-1.000 m), cahaya matahari sangat redup sehingga banyak biota menghasilkan cahayanya sendiri.",
    "Tahukah kamu? Zona Abisal berada di kedalaman lebih dari 1.000 meter, gelap gulita, dingin, dan bertekanan sangat tinggi.",
    "Tahukah kamu? Lebih dari 8 juta ton sampah plastik masuk ke lautan setiap tahun dan mengancam rantai makanan laut.",
    "Tahukah kamu? Plankton adalah produsen utama di laut yang juga menyumbang lebih dari separuh oksigen di bumi.",
]