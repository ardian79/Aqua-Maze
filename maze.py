from settings import TILE_SIZE, MAZE_OFFSET_X, MAZE_OFFSET_Y

BASE_MAP = [
    "#############################",
    "#o....x....#.....#....x....o#",
    "#.####.###.#.###.#.###.####.#",
    "#.####.###.#.###.#.###.####.#",
    "#......x.............x......#",
    "#.####.#.###########.#.####.#",
    "#......#......#......#......#",
    "######.#.####   ####.#.######",
    "######.#.           .#.######",
    "######.#. #### #### .#.######",
    "      ... #  GGG  # ...      ",
    "######.#. ######### .#.######",
    "######.#.           .#.######",
    "######.#.###########.#.######",
    "#......x......#......x......#",
    "#.####.######.#.######.####.#",
    "#o...#........P........#...o#",
    "####.#.#.###########.#.#.####",
    "#......#......#......#......#",
    "#.###########.#.###########.#",
    "#......x.............x......#",
    "#############################",
]

EXTRA_PLASTIC = {
    2: [(4, 14), (6, 3), (6, 25), (20, 14)],
    3: [(4, 14), (6, 3), (6, 25), (20, 14), (14, 11), (14, 17), (18, 11), (18, 17)],
}
TILE_ITEMS = {".": "plankton", "x": "microplastic", "o": "bubble"}


class Maze:
    def __init__(self, level=1):
        self.player_spawn = (14, 16)
        self.load_level(level)

    def load_level(self, level):
        self.level = level
        self.grid = [list(row) for row in BASE_MAP]
        self.enemy_spawns = []
        self.plankton_remaining = 0

        for r, c in EXTRA_PLASTIC.get(min(level, 3), ()):
            if self.grid[r][c] == ".":
                self.grid[r][c] = "x"

        for r, row in enumerate(self.grid):
            for c, cell in enumerate(row):
                if cell == "P":
                    self.player_spawn = (c, r)
                    row[c] = " "
                elif cell == "G":
                    self.enemy_spawns.append((c, r))
                    row[c] = " "
                elif cell == ".":
                    self.plankton_remaining += 1

    def is_wall(self, col, row):
        cols = len(self.grid[0])
        if row == 10 and not 0 <= col < cols:
            return False
        if not (0 <= row < len(self.grid) and 0 <= col < cols):
            return True
        return self.grid[row][col] == "#"

    def grid_to_pixel(self, col, row):
        return (
            MAZE_OFFSET_X + col * TILE_SIZE + TILE_SIZE // 2,
            MAZE_OFFSET_Y + row * TILE_SIZE + TILE_SIZE // 2,
        )

    def pixel_to_grid(self, x, y):
        return int((x - MAZE_OFFSET_X) // TILE_SIZE), int((y - MAZE_OFFSET_Y) // TILE_SIZE)

    def eat_tile(self, col, row):
        if 0 <= row < len(self.grid) and 0 <= col < len(self.grid[0]):
            item = TILE_ITEMS.get(self.grid[row][col])
            if item:
                self.grid[row][col] = " "
                if item == "plankton":
                    self.plankton_remaining -= 1
                return item
        return None
