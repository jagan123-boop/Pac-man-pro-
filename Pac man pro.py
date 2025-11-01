import pygame, sys, random
pygame.init()

# --- Game setup ---
WIDTH, HEIGHT = 560, 620
FPS = 60
TILE = 20
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pac-Man (Python Edition)")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 32)

# --- Colors ---
BLACK = (0, 0, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
RED = (255, 50, 50)
WHITE = (255, 255, 255)

# --- Map (simple maze layout) ---
maze = [
    "############################",
    "#............##............#",
    "#.####.#####.##.#####.####.#",
    "#o####.#####.##.#####.####o#",
    "#.####.#####.##.#####.####.#",
    "#..........................#",
    "#.####.##.########.##.####.#",
    "#.####.##.########.##.####.#",
    "#......##....##....##......#",
    "######.##### ## #####.######",
    "#............##............#",
    "############################"
]
ROWS, COLS = len(maze), len(maze[0])
GRID_OFFSET_Y = 60

# --- Helper functions ---
def tile_to_pos(col, row):
    return col * TILE + TILE // 2, row * TILE + TILE // 2 + GRID_OFFSET_Y

def is_wall(col, row):
    if 0 <= row < ROWS and 0 <= col < COLS:
        return maze[row][col] == '#'
    return True

# --- Player class ---
class Player:
    def __init__(self):
        self.col, self.row = 1, 1
        self.x, self.y = tile_to_pos(self.col, self.row)
        self.dir = (0, 0)
        self.next_dir = (0, 0)
        self.speed = 2
        self.score = 0
        self.lives = 3

    def update(self, pellets):
        if (self.x - TILE // 2) % TILE == 0 and (self.y - TILE // 2 - GRID_OFFSET_Y) % TILE == 0:
            col = int((self.x - TILE // 2) / TILE)
            row = int((self.y - TILE // 2 - GRID_OFFSET_Y) / TILE)
            if not is_wall(col + self.next_dir[0], row + self.next_dir[1]):
                self.dir = self.next_dir
            # Eat pellets
            if (col, row) in pellets:
                pellets.remove((col, row))
                self.score += 10

        # Move
        self.x += self.dir[0] * self.speed
        self.y += self.dir[1] * self.speed

    def draw(self, surf):
        pygame.draw.circle(surf, YELLOW, (int(self.x), int(self.y)), TILE // 2 - 2)

# --- Ghost class ---
class Ghost:
    def __init__(self, col, row, color):
        self.col, self.row = col, row
        self.x, self.y = tile_to_pos(col, row)
        self.dir = random.choice([(1,0),(-1,0),(0,1),(0,-1)])
        self.color = color
        self.speed = 2

    def update(self, player):
        if (self.x - TILE // 2) % TILE == 0 and (self.y - TILE // 2 - GRID_OFFSET_Y) % TILE == 0:
            col = int((self.x - TILE // 2) / TILE)
            row = int((self.y - TILE // 2 - GRID_OFFSET_Y) / TILE)
            directions = [(1,0),(-1,0),(0,1),(0,-1)]
            valid_dirs = []
            for d in directions:
                if not is_wall(col + d[0], row + d[1]):
                    valid_dirs.append(d)
            if valid_dirs:
                # Chase player direction bias
                best = min(valid_dirs, key=lambda d: abs((col+d[0])-int(player.x//TILE)) + abs((row+d[1])-int((player.y-GRID_OFFSET_Y)//TILE)))
                self.dir = random.choice([best] + valid_dirs*2)

        self.x += self.dir[0] * self.speed
        self.y += self.dir[1] * self.speed

    def draw(self, surf):
        pygame.draw.circle(surf, self.color, (int(self.x), int(self.y)), TILE // 2)

# --- Build pellets ---
pellets = []
for r, row in enumerate(maze):
    for c, ch in enumerate(row):
        if ch == '.':
            pellets.append((c, r))

# --- Create entities ---
player = Player()
ghosts = [
    Ghost(13, 5, RED),
    Ghost(15, 5, (255, 100, 255)),
    Ghost(13, 7, (0, 255, 255)),
]

# --- Game loop ---
running = True
win = False
game_over = False

while running:
    dt = clock.tick(FPS)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit(); sys.exit()
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT: player.next_dir = (-1, 0)
            elif event.key == pygame.K_RIGHT: player.next_dir = (1, 0)
            elif event.key == pygame.K_UP: player.next_dir = (0, -1)
            elif event.key == pygame.K_DOWN: player.next_dir = (0, 1)

    if not win and not game_over:
        player.update(pellets)
        for g in ghosts: g.update(player)

        # Collision check
        for g in ghosts:
            if (g.x - player.x) ** 2 + (g.y - player.y) ** 2 < (TILE - 6) ** 2:
                player.lives -= 1
                player.x, player.y = tile_to_pos(1, 1)
                if player.lives <= 0:
                    game_over = True

        if not pellets:
            win = True

    # --- Drawing ---
    screen.fill(BLACK)

    # Draw maze walls
    for r, row in enumerate(maze):
        for c, ch in enumerate(row):
            if ch == '#':
                pygame.draw.rect(screen, BLUE, (c*TILE, r*TILE + GRID_OFFSET_Y, TILE, TILE))

    # Draw pellets
    for c, r in pellets:
        x, y = tile_to_pos(c, r)
        pygame.draw.circle(screen, WHITE, (int(x), int(y)), 3)

    # Draw player & ghosts
    player.draw(screen)
    for g in ghosts: g.draw(screen)

    # Score & lives
    text = font.render(f"Score: {player.score}   Lives: {player.lives}", True, WHITE)
    screen.blit(text, (20, 20))

    if win:
        msg = font.render("YOU WIN! 🎉", True, YELLOW)
        screen.blit(msg, (WIDTH//2 - 60, HEIGHT//2))
    elif game_over:
        msg = font.render("GAME OVER 💀", True, RED)
        screen.blit(msg, (WIDTH//2 - 70, HEIGHT//2))

    pygame.display.flip()
