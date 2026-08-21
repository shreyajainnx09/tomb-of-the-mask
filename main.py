"""
Tomb of the Mask - a clone
---------------------------
Classic mechanic: you don't move step-by-step. You pick a direction and
slide until you hit a wall. The maze is procedurally generated and scrolls
as you descend. Walls shift color as you move. Collect gold coins and gems,
avoid spike traps, and try to go as deep as possible (or reach the goal).

Controls:
  Arrow keys / WASD  - slide in a direction
  R                  - restart
  Esc                - quit
"""

import sys
import random
import pygame

# ---------------------------------------------------------------- settings
CELL = 40                 # pixel size of one maze cell
COLS = 15                 # maze width in cells
ROWS = 400                # total maze height in cells (generated once)
SCREEN_W = COLS * CELL
SCREEN_H = 640
FPS = 60

# Movement animation speed (cells/second while sliding)
SLIDE_SPEED = 14.0

COIN_SCORE = 10
GEM_SCORE = 50

# A palette the walls cycle through as you play, just like the original's
# constantly-shifting color scheme.
PALETTES = [
    (61, 90, 254),
    (254, 61, 148),
    (61, 254, 143),
    (254, 176, 61),
    (163, 61, 254),
    (61, 220, 254),
    (254, 61, 61),
    (140, 254, 61),
]

BG_DARK = (18, 18, 26)
WHITE = (245, 245, 245)
GOLD = (255, 210, 60)
GEM_COLOR = (80, 220, 255)
SPIKE_COLOR = (230, 40, 40)
PLAYER_COLOR = (255, 255, 255)

random.seed()

# ------------------------------------------------------------ maze pieces
WALL = 1
FLOOR = 0


def generate_maze(cols, rows):
    """Recursive-backtracker maze on an odd-aligned grid, carved into a
    cols x rows grid of cells (1 = wall, 0 = floor). Grid is fully walled
    to start, then corridors are carved out."""
    grid = [[WALL for _ in range(cols)] for _ in range(rows)]

    def neighbors(cx, cy):
        dirs = [(0, -2), (0, 2), (-2, 0), (2, 0)]
        random.shuffle(dirs)
        for dx, dy in dirs:
            nx, ny = cx + dx, cy + dy
            if 1 <= nx < cols - 1 and 1 <= ny < rows - 1:
                yield nx, ny, dx, dy

    start_x, start_y = 1, 1
    grid[start_y][start_x] = FLOOR
    stack = [(start_x, start_y)]
    while stack:
        cx, cy = stack[-1]
        carved = False
        for nx, ny, dx, dy in neighbors(cx, cy):
            if grid[ny][nx] == WALL:
                grid[cy + dy // 2][cx + dx // 2] = FLOOR
                grid[ny][nx] = FLOOR
                stack.append((nx, ny))
                carved = True
                break
        if not carved:
            stack.pop()

    # Widen it a bit so sliding feels less claustrophobic: randomly knock
    # out some extra walls.
    for y in range(1, rows - 1):
        for x in range(1, cols - 1):
            if grid[y][x] == WALL and random.random() < 0.06:
                grid[y][x] = FLOOR

    return grid


def place_items(grid, cols, rows):
    coins, gems, spikes = set(), set(), set()
    floor_cells = [
        (x, y)
        for y in range(2, rows - 2)
        for x in range(1, cols - 1)
        if grid[y][x] == FLOOR
    ]
    random.shuffle(floor_cells)

    n_coins = len(floor_cells) // 6
    n_gems = len(floor_cells) // 40
    n_spikes = len(floor_cells) // 25

    for cell in floor_cells[:n_coins]:
        coins.add(cell)
    for cell in floor_cells[n_coins:n_coins + n_gems]:
        gems.add(cell)
    for cell in floor_cells[n_coins + n_gems:n_coins + n_gems + n_spikes]:
        if cell != (1, 1):
            spikes.add(cell)

    return coins, gems, spikes


# --------------------------------------------------------------- game obj
class Player:
    def __init__(self, cx, cy):
        self.cx, self.cy = cx, cy       # current cell (grid) position
        self.px, self.py = float(cx), float(cy)  # rendered (smooth) pos
        self.moving = False
        self.target = (cx, cy)
        self.dir = (0, 0)

    def start_slide(self, grid, dx, dy, cols, rows):
        if self.moving:
            return
        if dx == 0 and dy == 0:
            return
        x, y = self.cx, self.cy
        while True:
            nx, ny = x + dx, y + dy
            if nx < 0 or nx >= cols or ny < 0 or ny >= rows:
                break
            if grid[ny][nx] == WALL:
                break
            x, y = nx, ny
        if (x, y) != (self.cx, self.cy):
            self.target = (x, y)
            self.moving = True
            self.dir = (dx, dy)

    def update(self, dt):
        if not self.moving:
            return
        tx, ty = self.target
        step = SLIDE_SPEED * dt
        dx = tx - self.px
        dy = ty - self.py
        dist = (dx ** 2 + dy ** 2) ** 0.5
        if dist <= step or dist == 0:
            self.px, self.py = float(tx), float(ty)
            self.cx, self.cy = tx, ty
            self.moving = False
        else:
            self.px += step * dx / dist
            self.py += step * dy / dist


# ------------------------------------------------------------------- game
class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Tomb of the Mask - Clone")
        self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("arial", 24, bold=True)
        self.big_font = pygame.font.SysFont("arial", 48, bold=True)
        self.reset()

    def reset(self):
        self.grid = generate_maze(COLS, ROWS)
        self.coins, self.gems, self.spikes = place_items(self.grid, COLS, ROWS)
        self.player = Player(1, 1)
        self.score = 0
        self.move_count = 0
        self.game_over = False
        self.win = False
        self.camera_y = 0.0
        self.goal = (COLS - 2, ROWS - 2)
        self.grid[self.goal[1]][self.goal[0]] = FLOOR
        self.start_ticks = pygame.time.get_ticks()

    def palette_color(self):
        idx = (self.move_count // 3) % len(PALETTES)
        c1 = PALETTES[idx]
        c2 = PALETTES[(idx + 1) % len(PALETTES)]
        t = (self.move_count % 3) / 3
        return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))

    # ---------------------------------------------------------- input
    def handle_key(self, key):
        if self.game_over:
            if key == pygame.K_r:
                self.reset()
            return
        dirs = {
            pygame.K_UP: (0, -1), pygame.K_w: (0, -1),
            pygame.K_DOWN: (0, 1), pygame.K_s: (0, 1),
            pygame.K_LEFT: (-1, 0), pygame.K_a: (-1, 0),
            pygame.K_RIGHT: (1, 0), pygame.K_d: (1, 0),
        }
        if key in dirs:
            dx, dy = dirs[key]
            before = (self.player.cx, self.player.cy)
            self.player.start_slide(self.grid, dx, dy, COLS, ROWS)
            if (self.player.target) != before:
                self.move_count += 1

    # --------------------------------------------------------- update
    def update(self, dt):
        if self.game_over:
            return
        self.player.update(dt)

        cell = (self.player.cx, self.player.cy)
        if cell in self.coins:
            self.coins.remove(cell)
            self.score += COIN_SCORE
        if cell in self.gems:
            self.gems.remove(cell)
            self.score += GEM_SCORE
        if cell in self.spikes and not self.player.moving:
            self.game_over = True
        if cell == self.goal:
            self.game_over = True
            self.win = True

        # camera follows player, keeping them roughly in upper-middle third
        target_cam = self.player.py * CELL - SCREEN_H * 0.35
        target_cam = max(0, target_cam)
        self.camera_y += (target_cam - self.camera_y) * min(1.0, dt * 6)

    # ----------------------------------------------------------- draw
    def draw(self):
        self.screen.fill(BG_DARK)
        wall_color = self.palette_color()

        first_row = max(0, int(self.camera_y // CELL) - 1)
        last_row = min(ROWS, first_row + SCREEN_H // CELL + 3)

        for y in range(first_row, last_row):
            for x in range(COLS):
                sx = x * CELL
                sy = y * CELL - self.camera_y
                if self.grid[y][x] == WALL:
                    pygame.draw.rect(self.screen, wall_color, (sx, sy, CELL, CELL))
                    pygame.draw.rect(self.screen, BG_DARK, (sx, sy, CELL, CELL), 1)

        for (x, y) in self.coins:
            if first_row <= y <= last_row:
                cx = x * CELL + CELL // 2
                cy = y * CELL + CELL // 2 - self.camera_y
                pygame.draw.circle(self.screen, GOLD, (int(cx), int(cy)), CELL // 6)

        for (x, y) in self.gems:
            if first_row <= y <= last_row:
                cx = x * CELL + CELL // 2
                cy = y * CELL + CELL // 2 - self.camera_y
                pts = [(cx, cy - 10), (cx + 8, cy), (cx, cy + 10), (cx - 8, cy)]
                pygame.draw.polygon(self.screen, GEM_COLOR, pts)

        for (x, y) in self.spikes:
            if first_row <= y <= last_row:
                sx = x * CELL
                sy = y * CELL - self.camera_y
                pygame.draw.polygon(
                    self.screen, SPIKE_COLOR,
                    [(sx + 6, sy + CELL - 4), (sx + CELL // 2, sy + 6), (sx + CELL - 6, sy + CELL - 4)]
                )

        px = self.player.px * CELL + CELL // 2
        py = self.player.py * CELL + CELL // 2 - self.camera_y
        pygame.draw.circle(self.screen, PLAYER_COLOR, (int(px), int(py)), CELL // 3)
        pygame.draw.circle(self.screen, wall_color, (int(px), int(py)), CELL // 3, 3)

        hud = self.font.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(hud, (10, 10))
        depth = self.font.render(f"Depth: {self.player.cy}/{ROWS}", True, WHITE)
        self.screen.blit(depth, (10, 36))

        if self.game_over:
            overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 170))
            self.screen.blit(overlay, (0, 0))
            msg = "YOU ESCAPED!" if self.win else "YOU DIED"
            color = GOLD if self.win else SPIKE_COLOR
            text = self.big_font.render(msg, True, color)
            self.screen.blit(text, text.get_rect(center=(SCREEN_W // 2, SCREEN_H // 2 - 30)))
            sub = self.font.render(f"Final score: {self.score}  -  Press R to restart", True, WHITE)
            self.screen.blit(sub, sub.get_rect(center=(SCREEN_W // 2, SCREEN_H // 2 + 30)))

        pygame.display.flip()

    # ------------------------------------------------------------ loop
    def run(self):
        while True:
            dt = self.clock.tick(FPS) / 1000.0
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()
                    self.handle_key(event.key)
            self.update(dt)
            self.draw()


if __name__ == "__main__":
    Game().run()
