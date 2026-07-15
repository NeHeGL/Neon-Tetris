import pygame
import random
import sys
import os
import math

# --- Constants ---
SCREEN_WIDTH = 900
SCREEN_HEIGHT = 750
GRID_SIZE = 32

PLAY_AREA_WIDTH = 10
PLAY_AREA_HEIGHT = 20

BOARD_WIDTH = PLAY_AREA_WIDTH * GRID_SIZE   # 320 px
BOARD_HEIGHT = PLAY_AREA_HEIGHT * GRID_SIZE # 640 px

# Centers the board
BOARD_LEFT = (SCREEN_WIDTH - BOARD_WIDTH) // 2   # 290 px
BOARD_TOP = (SCREEN_HEIGHT - BOARD_HEIGHT) // 2  # 55 px

# Game States
START_SCREEN = 0
PLAYING = 1
PAUSED = 2
GAME_OVER = 3

# Colors (Cyberpunk / Modern Dark theme)
COLOR_BG = (10, 11, 16)            # Deep dark background
COLOR_BOARD_BG = (16, 17, 24)       # Dark slate for the board
COLOR_GRID = (25, 28, 38)          # Cyber blue/gray grid lines
COLOR_PANEL_BG = (20, 22, 32)      # Panel background
COLOR_PANEL_BORDER = (45, 50, 70)  # Faint gray-blue borders

# Neon Piece Colors
CYAN = (0, 240, 240)
YELLOW = (240, 240, 0)
PURPLE = (160, 0, 240)
GREEN = (0, 240, 0)
RED = (240, 0, 0)
BLUE = (0, 0, 240)
ORANGE = (240, 160, 0)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

SHAPE_COLORS = {
    'I': CYAN,
    'O': YELLOW,
    'T': PURPLE,
    'S': GREEN,
    'Z': RED,
    'J': BLUE,
    'L': ORANGE
}

# Standard Tetris shapes representations
SHAPES = {
    'I': [[0, 0, 0, 0],
          [1, 1, 1, 1],
          [0, 0, 0, 0],
          [0, 0, 0, 0]],
    'O': [[1, 1],
          [1, 1]],
    'T': [[0, 1, 0],
          [1, 1, 1],
          [0, 0, 0]],
    'S': [[0, 1, 1],
          [1, 1, 0],
          [0, 0, 0]],
    'Z': [[1, 1, 0],
          [0, 1, 1],
          [0, 0, 0]],
    'J': [[1, 0, 0],
          [1, 1, 1],
          [0, 0, 0]],
    'L': [[0, 0, 1],
          [1, 1, 1],
          [0, 0, 0]]
}

# Simple Wall Kick Offsets
KICKS = [
    (0, 0),
    (-1, 0),
    (1, 0),
    (0, -1),
    (-2, 0),
    (2, 0),
    (0, -2)
]

# --- Helper Functions ---

def get_font(name, size, bold=False, italic=False):
    """Try loading preferred fonts, fallback gracefully if not installed."""
    fonts = [name, 'Segoe UI', 'Impact', 'Trebuchet MS', 'Arial']
    for f in fonts:
        try:
            return pygame.font.SysFont(f, size, bold=bold, italic=italic)
        except Exception:
            continue
    return pygame.font.Font(None, size)

def load_high_score():
    """Load high score from local text file."""
    if os.path.exists("highscore.txt"):
        try:
            with open("highscore.txt", "r") as f:
                return int(f.read().strip())
        except ValueError:
            return 0
    return 0

def save_high_score(score):
    """Save high score to local text file."""
    try:
        with open("highscore.txt", "w") as f:
            f.write(str(score))
    except Exception:
        pass

# --- Particles ---

class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.vx = random.uniform(-3, 3)
        self.vy = random.uniform(-5, 1)
        self.color = color
        self.life = 1.0
        self.decay = random.uniform(0.015, 0.035)
        self.size = random.uniform(3, 7)

    def update(self, dt):
        # Scale physics changes based on dt (normalized around 60 FPS = 16.6ms)
        time_factor = dt / 16.67
        self.x += self.vx * time_factor
        self.y += self.vy * time_factor
        self.vy += 0.15 * time_factor  # Gravity
        self.life -= self.decay * time_factor

    def draw(self, surface):
        if self.life > 0:
            # Darken color to fade into background blackness
            r = min(255, max(0, int(self.color[0] * self.life)))
            g = min(255, max(0, int(self.color[1] * self.life)))
            b = min(255, max(0, int(self.color[2] * self.life)))
            radius = max(1, int(self.size * self.life))
            pygame.draw.circle(surface, (r, g, b), (int(self.x), int(self.y)), radius)

# --- Floating Background Pieces ---

class FloatingPiece:
    def __init__(self):
        self.reset()
        # Start at random positions
        self.y = random.randint(-200, SCREEN_HEIGHT)

    def reset(self):
        self.shape_type = random.choice(list(SHAPES.keys()))
        self.matrix = SHAPES[self.shape_type]
        self.color = SHAPE_COLORS[self.shape_type]
        self.x = random.randint(50, SCREEN_WIDTH - 50)
        self.y = -150
        self.speed = random.uniform(0.3, 1.2)
        self.angle = random.uniform(0, 360)
        self.rot_speed = random.uniform(-0.6, 0.6)
        self.scale = random.uniform(0.6, 1.3)

    def update(self, dt):
        time_factor = dt / 16.67
        self.y += self.speed * time_factor
        self.angle += self.rot_speed * time_factor
        if self.y > SCREEN_HEIGHT + 100:
            self.reset()

    def draw(self, surface):
        grid_size = 20
        rows = len(self.matrix)
        cols = len(self.matrix[0])
        w = cols * grid_size
        h = rows * grid_size

        # Create temporary surface with transparent alpha
        temp_surf = pygame.Surface((w, h), pygame.SRCALPHA)
        for r in range(rows):
            for c in range(cols):
                if self.matrix[r][c]:
                    rect = pygame.Rect(c * grid_size, r * grid_size, grid_size, grid_size)
                    pygame.draw.rect(temp_surf, self.color, rect, border_radius=4)
                    pygame.draw.rect(temp_surf, BLACK, rect, width=1, border_radius=4)

        # Set faint opacity for background overlay
        temp_surf.set_alpha(35)

        # Rotate and scale surface
        rotated_surf = pygame.transform.rotozoom(temp_surf, self.angle, self.scale)
        rot_rect = rotated_surf.get_rect(center=(int(self.x), int(self.y)))
        surface.blit(rotated_surf, rot_rect)

# --- Active Piece Class ---

class Piece:
    def __init__(self, shape_type):
        self.shape_type = shape_type
        self.matrix = [row[:] for row in SHAPES[shape_type]]
        self.color = SHAPE_COLORS[shape_type]
        # Initial spawning horizontal center
        self.x = (PLAY_AREA_WIDTH - len(self.matrix)) // 2
        # Start coordinate adjusting based on piece height
        if shape_type == 'I':
            self.y = -2
        elif shape_type == 'O':
            self.y = 0
        else:
            self.y = -1

# --- Piece Generator (7-Bag System) ---

class BagGenerator:
    def __init__(self):
        self.bag = []

    def next_piece(self):
        if not self.bag:
            self.bag = list(SHAPES.keys())
            random.shuffle(self.bag)
        return self.bag.pop()

# --- Main Game Manager ---

class Game:
    def __init__(self, screen):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.state = START_SCREEN

        # Load Fonts
        self.font_huge = get_font('Helvetica', 60, bold=True)
        self.font_title = get_font('Helvetica', 40, bold=True)
        self.font_header = get_font('Helvetica', 22, bold=True)
        self.font_value = get_font('Helvetica', 32, bold=True)
        self.font_desc = get_font('Segoe UI', 15)
        self.font_key = get_font('Segoe UI', 13, bold=True)

        self.high_score = load_high_score()
        self.floating_pieces = [FloatingPiece() for _ in range(12)]

        # Controls input timing configuration
        self.das_delay = 180  # ms delay before repeating
        self.das_repeat = 35  # ms delay between moves
        self.soft_drop_repeat = 30 # ms delay between soft drops

        self.reset_game()

    def reset_game(self):
        self.board = [[BLACK for _ in range(PLAY_AREA_WIDTH)] for _ in range(PLAY_AREA_HEIGHT)]
        self.bag_generator = BagGenerator()
        
        # Populate Next Queue
        self.next_queue = [self.bag_generator.next_piece() for _ in range(4)]
        self.current_piece = None
        self.held_piece_type = None
        self.hold_used = False

        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        self.new_high_score_achieved = False

        self.fall_time = 0
        self.lock_delay_timer = 0
        self.lock_delay_resets = 0

        # Animation states
        self.clearing_lines = []
        self.clear_anim_timer = 0
        self.particles = []
        self.screen_shake = 0.0

        # Movement tracking
        self.key_down_active = {
            pygame.K_LEFT: False,
            pygame.K_RIGHT: False,
            pygame.K_DOWN: False
        }
        self.key_das_timers = {pygame.K_LEFT: 0, pygame.K_RIGHT: 0, pygame.K_DOWN: 0}
        self.key_repeat_timers = {pygame.K_LEFT: 0, pygame.K_RIGHT: 0, pygame.K_DOWN: 0}

        self.spawn_next_piece()

    def spawn_next_piece(self):
        self.hold_used = False
        next_type = self.next_queue.pop(0)
        self.next_queue.append(self.bag_generator.next_piece())
        
        self.current_piece = Piece(next_type)
        self.lock_delay_timer = 0
        self.lock_delay_resets = 0

        # Check for immediate collision at spawn
        if self.check_collision():
            # Game Over!
            self.state = GAME_OVER
            if self.score > self.high_score:
                self.high_score = self.score
                save_high_score(self.high_score)
                self.new_high_score_achieved = True

    def hold_piece(self):
        if self.hold_used or self.state != PLAYING:
            return
        
        self.hold_used = True
        curr_type = self.current_piece.shape_type

        # Clear inputs to prevent drifting
        for key in self.key_down_active:
            self.key_down_active[key] = False

        if self.held_piece_type is None:
            self.held_piece_type = curr_type
            self.spawn_next_piece()
        else:
            prev_hold = self.held_piece_type
            self.held_piece_type = curr_type
            self.current_piece = Piece(prev_hold)
            self.lock_delay_timer = 0
            self.lock_delay_resets = 0

            # Collision check on swap
            if self.check_collision():
                self.state = GAME_OVER
                if self.score > self.high_score:
                    self.high_score = self.score
                    save_high_score(self.high_score)
                    self.new_high_score_achieved = True

    def check_collision(self, offset_x=0, offset_y=0, temp_matrix=None):
        piece = self.current_piece
        matrix = temp_matrix if temp_matrix is not None else piece.matrix
        for r in range(len(matrix)):
            for c in range(len(matrix[r])):
                if matrix[r][c]:
                    tx = piece.x + c + offset_x
                    ty = piece.y + r + offset_y

                    # Boundaries
                    if tx < 0 or tx >= PLAY_AREA_WIDTH:
                        return True
                    if ty >= PLAY_AREA_HEIGHT:
                        return True
                    if ty >= 0:
                        if self.board[ty][tx] != BLACK:
                            return True
        return False

    def move(self, dx, dy):
        if self.state != PLAYING:
            return False
        if not self.check_collision(dx, dy):
            self.current_piece.x += dx
            self.current_piece.y += dy

            # Reset lock delay if sliding/rotating on the ground
            if self.check_collision(0, 1):
                if self.lock_delay_resets < 15:
                    self.lock_delay_timer = 0
                    self.lock_delay_resets += 1
            return True
        return False

    def rotate(self, clockwise=True):
        if self.state != PLAYING or not self.current_piece:
            return
        
        old_matrix = self.current_piece.matrix
        if clockwise:
            new_matrix = [list(x) for x in zip(*old_matrix[::-1])]
        else:
            new_matrix = [list(x) for x in zip(*old_matrix)][::-1]

        # Wall Kick testing
        for dx, dy in KICKS:
            if not self.check_collision(dx, dy, temp_matrix=new_matrix):
                self.current_piece.matrix = new_matrix
                self.current_piece.x += dx
                self.current_piece.y += dy

                # Reset lock delay if on ground
                if self.check_collision(0, 1):
                    if self.lock_delay_resets < 15:
                        self.lock_delay_timer = 0
                        self.lock_delay_resets += 1
                return

    def get_ghost_y(self):
        piece = self.current_piece
        ghost_y = piece.y
        while not self.check_collision(offset_x=0, offset_y=ghost_y - piece.y + 1):
            ghost_y += 1
        return ghost_y

    def hard_drop(self):
        if self.state != PLAYING or not self.current_piece:
            return
        
        ghost_y = self.get_ghost_y()
        drop_dist = ghost_y - self.current_piece.y
        self.score += drop_dist * 2
        self.current_piece.y = ghost_y

        # Spawn impact particles at bottom of dropped piece
        self.spawn_impact_particles()
        self.screen_shake = 7.0
        self.lock_current_piece()

    def spawn_impact_particles(self):
        piece = self.current_piece
        for r in range(len(piece.matrix)):
            for c in range(len(piece.matrix[r])):
                if piece.matrix[r][c]:
                    # Find if it is the bottom-most cell in its column
                    is_bottom = True
                    for r_below in range(r + 1, len(piece.matrix)):
                        if piece.matrix[r_below][c]:
                            is_bottom = False
                            break
                    if is_bottom:
                        px = BOARD_LEFT + (piece.x + c) * GRID_SIZE + GRID_SIZE // 2
                        py = BOARD_TOP + (piece.y + r + 1) * GRID_SIZE
                        for _ in range(4):
                            self.particles.append(Particle(px, py, (220, 220, 220)))

    def lock_current_piece(self):
        piece = self.current_piece
        # Lock to grid
        top_out = False
        for r in range(len(piece.matrix)):
            for c in range(len(piece.matrix[r])):
                if piece.matrix[r][c]:
                    tx = piece.x + c
                    ty = piece.y + r
                    if ty >= 0:
                        self.board[ty][tx] = piece.color
                    else:
                        top_out = True

        if top_out:
            self.state = GAME_OVER
            if self.score > self.high_score:
                self.high_score = self.score
                save_high_score(self.high_score)
                self.new_high_score_achieved = True
            return

        # Check for line clears
        full_lines = []
        for r in range(PLAY_AREA_HEIGHT):
            if all(self.board[r][c] != BLACK for c in range(PLAY_AREA_WIDTH)):
                full_lines.append(r)

        if full_lines:
            self.clearing_lines = full_lines
            self.clear_anim_timer = 250  # 250 milliseconds flash animation
            
            # Spawn neon burst particles matching cleared cell colors
            for r in full_lines:
                for c in range(PLAY_AREA_WIDTH):
                    cell_color = self.board[r][c]
                    px = BOARD_LEFT + c * GRID_SIZE + GRID_SIZE // 2
                    py = BOARD_TOP + r * GRID_SIZE + GRID_SIZE // 2
                    for _ in range(5):
                        self.particles.append(Particle(px, py, cell_color))

            self.screen_shake = 6.0 + len(full_lines) * 3.0
        else:
            self.spawn_next_piece()

    def finish_line_clear(self):
        # Clear selected full rows and push empty rows on top
        for r in sorted(self.clearing_lines):
            self.board.pop(r)
            self.board.insert(0, [BLACK for _ in range(PLAY_AREA_WIDTH)])

        # Scoring
        score_multiplier = [0, 100, 300, 500, 800]
        clears = len(self.clearing_lines)
        if clears > 0:
            self.score += score_multiplier[min(4, clears)] * self.level
            self.lines_cleared += clears
            self.level = 1 + self.lines_cleared // 10

        self.clearing_lines = []
        self.spawn_next_piece()

    def toggle_pause(self):
        if self.state == PLAYING:
            self.state = PAUSED
        elif self.state == PAUSED:
            self.state = PLAYING

    # --- Game Loops / Events ---

    def handle_inputs(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            elif event.type == pygame.KEYDOWN:
                if self.state == START_SCREEN:
                    self.reset_game()
                    self.state = PLAYING
                    return

                elif self.state == GAME_OVER:
                    if event.key == pygame.K_r:
                        self.reset_game()
                        self.state = PLAYING
                    elif event.key == pygame.K_q:
                        pygame.quit()
                        sys.exit()

                elif self.state == PAUSED:
                    if event.key in [pygame.K_p, pygame.K_ESCAPE]:
                        self.toggle_pause()
                    elif event.key == pygame.K_q:
                        pygame.quit()
                        sys.exit()

                elif self.state == PLAYING:
                    if event.key == pygame.K_LEFT or event.key == pygame.K_a:
                        self.move(-1, 0)
                        self.key_down_active[pygame.K_LEFT] = True
                        self.key_das_timers[pygame.K_LEFT] = 0
                        self.key_repeat_timers[pygame.K_LEFT] = 0
                        self.key_down_active[pygame.K_RIGHT] = False  # Lock opposing

                    elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                        self.move(1, 0)
                        self.key_down_active[pygame.K_RIGHT] = True
                        self.key_das_timers[pygame.K_RIGHT] = 0
                        self.key_repeat_timers[pygame.K_RIGHT] = 0
                        self.key_down_active[pygame.K_LEFT] = False  # Lock opposing

                    elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                        self.move(0, 1)
                        self.key_down_active[pygame.K_DOWN] = True
                        self.key_das_timers[pygame.K_DOWN] = 0
                        self.key_repeat_timers[pygame.K_DOWN] = 0

                    elif event.key in [pygame.K_UP, pygame.K_w]:
                        self.rotate(clockwise=True)

                    elif event.key == pygame.K_z:
                        self.rotate(clockwise=False)

                    elif event.key == pygame.K_SPACE:
                        self.hard_drop()

                    elif event.key in [pygame.K_c, pygame.K_LSHIFT]:
                        self.hold_piece()

                    elif event.key in [pygame.K_p, pygame.K_ESCAPE]:
                        self.toggle_pause()

            elif event.type == pygame.KEYUP:
                if self.state == PLAYING:
                    if event.key in [pygame.K_LEFT, pygame.K_a]:
                        self.key_down_active[pygame.K_LEFT] = False
                    elif event.key in [pygame.K_RIGHT, pygame.K_d]:
                        self.key_down_active[pygame.K_RIGHT] = False
                    elif event.key in [pygame.K_DOWN, pygame.K_s]:
                        self.key_down_active[pygame.K_DOWN] = False

    def update(self, dt):
        # Update background floating pieces
        for fp in self.floating_pieces:
            fp.update(dt)

        # Update active particle list
        for p in self.particles[:]:
            p.update(dt)
            if p.life <= 0:
                self.particles.remove(p)

        # Update screen shake decay
        if self.screen_shake > 0:
            self.screen_shake -= dt * 0.018
            if self.screen_shake < 0:
                self.screen_shake = 0

        # Normal playing updates
        if self.state == PLAYING:
            # DAS (Delayed Auto Shift) sideways movement updates
            for key in [pygame.K_LEFT, pygame.K_RIGHT]:
                if self.key_down_active[key]:
                    self.key_das_timers[key] += dt
                    if self.key_das_timers[key] >= self.das_delay:
                        self.key_repeat_timers[key] += dt
                        if self.key_repeat_timers[key] >= self.das_repeat:
                            dx = -1 if key == pygame.K_LEFT else 1
                            self.move(dx, 0)
                            self.key_repeat_timers[key] -= self.das_repeat

            # DAS soft dropping movement updates
            if self.key_down_active[pygame.K_DOWN]:
                self.key_das_timers[pygame.K_DOWN] += dt
                self.key_repeat_timers[pygame.K_DOWN] += dt
                if self.key_repeat_timers[pygame.K_DOWN] >= self.soft_drop_repeat:
                    if self.move(0, 1):
                        self.score += 1
                    self.key_repeat_timers[pygame.K_DOWN] -= self.soft_drop_repeat

            # Line clear animation update
            if self.clear_anim_timer > 0:
                self.clear_anim_timer -= dt
                if self.clear_anim_timer <= 0:
                    self.finish_line_clear()
            else:
                # Gravity updates
                self.fall_time += dt
                # Dynamic speed formula based on level (faster speeds for higher levels)
                fall_speed = max(50, 700 - (self.level - 1) * 75)
                if self.fall_time >= fall_speed:
                    self.fall_time = 0
                    if not self.check_collision(0, 1):
                        self.current_piece.y += 1
                        self.lock_delay_timer = 0
                        self.lock_delay_resets = 0

                # Lock delay logic when touching ground
                if self.check_collision(0, 1):
                    self.lock_delay_timer += dt
                    if self.lock_delay_timer >= 500:  # 500 ms delay
                        self.lock_current_piece()
                else:
                    self.lock_delay_timer = 0

    # --- Rendering Methods ---

    def draw_block(self, surface, x, y, size, color, is_ghost=False):
        rect = pygame.Rect(x, y, size, size)
        if is_ghost:
            # Hollow outline for ghost block
            pygame.draw.rect(surface, color, rect, width=2, border_radius=6)
        else:
            # Glossy neon 3D looking block
            pygame.draw.rect(surface, color, rect, border_radius=6)

            # High gloss accent (top/left edge highlighting)
            light_accent = (
                min(255, int(color[0] * 1.35)),
                min(255, int(color[1] * 1.35)),
                min(255, int(color[2] * 1.35))
            )
            inner_rect = pygame.Rect(x + 3, y + 3, size - 6, size - 6)
            pygame.draw.rect(surface, light_accent, inner_rect, border_radius=4)

            # Darkened core fill
            core_dark = (
                max(0, int(color[0] * 0.85)),
                max(0, int(color[1] * 0.85)),
                max(0, int(color[2] * 0.85))
            )
            core_rect = pygame.Rect(x + 6, y + 6, size - 12, size - 12)
            pygame.draw.rect(surface, core_dark, core_rect, border_radius=3)

            # Inner subtle shine
            shine_rect = pygame.Rect(x + 7, y + 7, (size - 12) // 2, (size - 12) // 2)
            pygame.draw.rect(surface, light_accent, shine_rect, border_radius=2)

            # Split border edge lines
            pygame.draw.rect(surface, COLOR_BOARD_BG, rect, width=1, border_radius=6)

    def draw_panel(self, surface, rect, title):
        # Semi-transparent glass box background
        pygame.draw.rect(surface, COLOR_PANEL_BG, rect, border_radius=12)
        # Smooth cyber line borders
        pygame.draw.rect(surface, COLOR_PANEL_BORDER, rect, width=2, border_radius=12)

        if title:
            title_surf = self.font_header.render(title, True, (160, 170, 200))
            title_rect = title_surf.get_rect(center=(rect.centerx, rect.y + 25))
            surface.blit(title_surf, title_rect)

            # Separator line under header
            sep_y = rect.y + 45
            pygame.draw.line(surface, COLOR_PANEL_BORDER, (rect.x + 15, sep_y), (rect.x + rect.width - 15, sep_y), 1)

    def draw_piece_preview(self, surface, piece_type, center_x, center_y, grid_size=22):
        if not piece_type:
            return
        matrix = SHAPES[piece_type]
        color = SHAPE_COLORS[piece_type]

        rows = len(matrix)
        cols = len(matrix[0])

        # Figure out tight bounding box of active piece cells to draw perfectly centered
        active_r, active_c = [], []
        for r in range(rows):
            for c in range(cols):
                if matrix[r][c]:
                    active_r.append(r)
                    active_c.append(c)

        if not active_r:
            return

        min_r, max_r = min(active_r), max(active_r)
        min_c, max_c = min(active_c), max(active_c)

        w_blocks = max_c - min_c + 1
        h_blocks = max_r - min_r + 1

        start_x = center_x - (w_blocks * grid_size) // 2
        start_y = center_y - (h_blocks * grid_size) // 2

        for r in range(rows):
            for c in range(cols):
                if matrix[r][c]:
                    bx = start_x + (c - min_c) * grid_size
                    by = start_y + (r - min_r) * grid_size
                    self.draw_block(surface, bx, by, grid_size, color)

    def draw_key_guide(self, surface, x, y, key_txt, desc_txt):
        key_surf = self.font_key.render(key_txt, True, WHITE)
        key_rect = key_surf.get_rect()

        box_w = max(45, key_rect.width + 12)
        box_h = 24
        box_rect = pygame.Rect(x, y - 2, box_w, box_h)

        # Key Cap rounded border boxes
        pygame.draw.rect(surface, (30, 32, 45), box_rect, border_radius=6)
        pygame.draw.rect(surface, (55, 60, 85), box_rect, width=1, border_radius=6)

        key_surf_rect = key_surf.get_rect(center=box_rect.center)
        surface.blit(key_surf, key_surf_rect)

        # Label description text right next to key box
        desc_surf = self.font_desc.render(desc_txt, True, (160, 165, 185))
        desc_rect = desc_surf.get_rect(midleft=(box_rect.right + 10, box_rect.centery))
        surface.blit(desc_surf, desc_rect)

    def draw_ghost_piece(self, surface):
        if self.state != PLAYING or not self.current_piece:
            return
        
        ghost_y = self.get_ghost_y()
        piece = self.current_piece
        
        # Only render ghost projection if it is lower than active piece
        if ghost_y > piece.y:
            for r in range(len(piece.matrix)):
                for c in range(len(piece.matrix[r])):
                    if piece.matrix[r][c]:
                        grid_y = ghost_y + r
                        if grid_y >= 0:
                            bx = BOARD_LEFT + (piece.x + c) * GRID_SIZE
                            by = BOARD_TOP + grid_y * GRID_SIZE
                            # Render outline with reduced brightness ghost color
                            ghost_color = (int(piece.color[0] * 0.45), int(piece.color[1] * 0.45), int(piece.color[2] * 0.45))
                            self.draw_block(surface, bx, by, GRID_SIZE, ghost_color, is_ghost=True)

    def draw_board(self, surface):
        # 1. Dark board background panel
        pygame.draw.rect(surface, COLOR_BOARD_BG, (BOARD_LEFT, BOARD_TOP, BOARD_WIDTH, BOARD_HEIGHT), border_radius=4)

        # 2. Draw vertical and horizontal grid lines
        for c in range(PLAY_AREA_WIDTH + 1):
            x = BOARD_LEFT + c * GRID_SIZE
            pygame.draw.line(surface, COLOR_GRID, (x, BOARD_TOP), (x, BOARD_TOP + BOARD_HEIGHT), 1)
        for r in range(PLAY_AREA_HEIGHT + 1):
            y = BOARD_TOP + r * GRID_SIZE
            pygame.draw.line(surface, COLOR_GRID, (BOARD_LEFT, y), (BOARD_LEFT + BOARD_WIDTH, y), 1)

        # 3. Draw stationary locked blocks on board
        for r in range(PLAY_AREA_HEIGHT):
            for c in range(PLAY_AREA_WIDTH):
                color = self.board[r][c]
                if color != BLACK:
                    bx = BOARD_LEFT + c * GRID_SIZE
                    by = BOARD_TOP + r * GRID_SIZE
                    self.draw_block(surface, bx, by, GRID_SIZE, color)

        # 4. Draw falling active piece
        if self.state == PLAYING and self.current_piece:
            piece = self.current_piece
            for r in range(len(piece.matrix)):
                for c in range(len(piece.matrix[r])):
                    if piece.matrix[r][c]:
                        grid_y = piece.y + r
                        if grid_y >= 0:
                            bx = BOARD_LEFT + (piece.x + c) * GRID_SIZE
                            by = BOARD_TOP + grid_y * GRID_SIZE
                            self.draw_block(surface, bx, by, GRID_SIZE, piece.color)

        # 5. Draw ghost placement projection
        self.draw_ghost_piece(surface)

        # 6. Draw glowing white flash animation for cleared lines
        if self.clear_anim_timer > 0 and self.clearing_lines:
            # Fading calculations from 255 (white) to 0 (black background fade)
            flash_intensity = int(255 * (self.clear_anim_timer / 250.0))
            flash_color = (flash_intensity, flash_intensity, flash_intensity)
            
            for r in self.clearing_lines:
                flash_rect = pygame.Rect(BOARD_LEFT + 1, BOARD_TOP + r * GRID_SIZE + 1, BOARD_WIDTH - 2, GRID_SIZE - 2)
                pygame.draw.rect(surface, flash_color, flash_rect)

        # 7. Beautiful neon glowing board frame outline
        board_border_rect = pygame.Rect(BOARD_LEFT - 3, BOARD_TOP - 3, BOARD_WIDTH + 6, BOARD_HEIGHT + 6)
        pygame.draw.rect(surface, COLOR_PANEL_BORDER, board_border_rect, width=3, border_radius=6)
        # Inner glowing highlights
        pygame.draw.rect(surface, CYAN, (BOARD_LEFT - 1, BOARD_TOP - 1, BOARD_WIDTH + 2, BOARD_HEIGHT + 2), width=1, border_radius=4)

    def draw(self, target_surface):
        # Create an intermediate main rendering surface to allow screen shake offsetting
        game_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        game_surface.fill(COLOR_BG)

        # Draw floating background shapes
        for fp in self.floating_pieces:
            fp.draw(game_surface)

        # Draw main Tetris Board
        self.draw_board(game_surface)

        # Draw active particles
        for p in self.particles:
            p.draw(game_surface)

        # --- Draw HUD Side Panels ---

        # Left Panel 1: HOLD piece preview window
        hold_panel_rect = pygame.Rect(30, 55, 230, 200)
        self.draw_panel(game_surface, hold_panel_rect, "HOLD")
        
        # Render held piece inside HOLD
        if self.held_piece_type:
            # If hold was used this turn, render it slightly greyed out
            if self.hold_used:
                # Faded piece preview
                self.draw_piece_preview(game_surface, self.held_piece_type, hold_panel_rect.centerx, hold_panel_rect.y + 120, grid_size=20)
            else:
                self.draw_piece_preview(game_surface, self.held_piece_type, hold_panel_rect.centerx, hold_panel_rect.y + 120, grid_size=22)
        else:
            empty_surf = self.font_desc.render("SHIFT TO HOLD", True, (90, 95, 120))
            empty_rect = empty_surf.get_rect(center=(hold_panel_rect.centerx, hold_panel_rect.y + 120))
            game_surface.blit(empty_surf, empty_rect)

        # Left Panel 2: Stats display panel
        stats_panel_rect = pygame.Rect(30, 280, 230, 415)
        self.draw_panel(game_surface, stats_panel_rect, "STATISTICS")
        
        # Render text statistics labels and values
        stats_data = [
            ("SCORE", f"{self.score:,}", CYAN),
            ("LEVEL", f"{self.level:02d}", YELLOW),
            ("LINES", f"{self.lines_cleared:03d}", ORANGE),
            ("HIGH SCORE", f"{self.high_score:,}", (255, 215, 0)) # Gold color
        ]
        
        y_offset = stats_panel_rect.y + 75
        for label, val, color in stats_data:
            # Label name
            lbl_surf = self.font_desc.render(label, True, (130, 137, 163))
            lbl_rect = lbl_surf.get_rect(center=(stats_panel_rect.centerx, y_offset))
            game_surface.blit(lbl_surf, lbl_rect)

            # Value integer
            val_surf = self.font_value.render(val, True, color)
            val_rect = val_surf.get_rect(center=(stats_panel_rect.centerx, y_offset + 25))
            game_surface.blit(val_surf, val_rect)
            
            y_offset += 80

        # Right Panel 1: Next pieces preview queue (next 3 pieces)
        next_panel_rect = pygame.Rect(640, 55, 230, 325)
        self.draw_panel(game_surface, next_panel_rect, "NEXT")
        
        # Display first 3 elements of queue vertically stacked
        slot_centers_y = [next_panel_rect.y + 105, next_panel_rect.y + 195, next_panel_rect.y + 275]
        for i in range(3):
            if i < len(self.next_queue):
                # Render smaller next pieces down the queue stack
                g_size = 22 if i == 0 else 18
                self.draw_piece_preview(game_surface, self.next_queue[i], next_panel_rect.centerx, slot_centers_y[i], grid_size=g_size)

        # Right Panel 2: Controls guide cheat sheet
        ctrl_panel_rect = pygame.Rect(640, 405, 230, 290)
        self.draw_panel(game_surface, ctrl_panel_rect, "CONTROLS")
        
        guides = [
            ("A, D", "Move Left / Right"),
            ("W", "Rotate CW"),
            ("Z", "Rotate CCW"),
            ("S", "Soft Drop"),
            ("Space", "Hard Drop"),
            ("C / Shift", "Hold Piece"),
            ("P / Esc", "Pause Game")
        ]
        
        y_offset = ctrl_panel_rect.y + 65
        for key_txt, desc_txt in guides:
            self.draw_key_guide(game_surface, ctrl_panel_rect.x + 20, y_offset, key_txt, desc_txt)
            y_offset += 31

        # --- Screen States Overlays ---

        if self.state == START_SCREEN:
            # Dim overlay
            dim_surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            dim_surf.fill(BLACK)
            dim_surf.set_alpha(190)
            game_surface.blit(dim_surf, (0, 0))

            # Main Neon Title
            title_neon = self.font_huge.render("NEON", True, CYAN)
            title_neon_rect = title_neon.get_rect(center=(SCREEN_WIDTH // 2, 210))
            game_surface.blit(title_neon, title_neon_rect)

            title_tetris = self.font_huge.render("TETRIS", True, (255, 0, 128))
            title_tetris_rect = title_tetris.get_rect(center=(SCREEN_WIDTH // 2, 290))
            game_surface.blit(title_tetris, title_tetris_rect)

            # Flashing "PRESS ANY KEY TO START"
            ticks = pygame.time.get_ticks()
            flash_alpha = int(127 + 127 * math.cos(ticks * 0.005))
            flash_surf = self.font_value.render("PRESS ANY KEY TO START", True, WHITE)
            
            # Temporary surface for transparent text rendering
            temp_txt = pygame.Surface(flash_surf.get_size(), pygame.SRCALPHA)
            temp_txt.blit(flash_surf, (0, 0))
            temp_txt.set_alpha(flash_alpha)
            
            flash_rect = temp_txt.get_rect(center=(SCREEN_WIDTH // 2, 460))
            game_surface.blit(temp_txt, flash_rect)

            # High Score Display
            hs_lbl = self.font_desc.render("CURRENT HIGHEST RECORD", True, (130, 137, 163))
            hs_lbl_rect = hs_lbl.get_rect(center=(SCREEN_WIDTH // 2, 545))
            game_surface.blit(hs_lbl, hs_lbl_rect)

            hs_val = self.font_value.render(f"{self.high_score:,}", True, (255, 215, 0))
            hs_val_rect = hs_val.get_rect(center=(SCREEN_WIDTH // 2, 580))
            game_surface.blit(hs_val, hs_val_rect)

        elif self.state == PAUSED:
            # Dim overlay
            dim_surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            dim_surf.fill(BLACK)
            dim_surf.set_alpha(150)
            game_surface.blit(dim_surf, (0, 0))

            # Glass Paused dialogue card
            card_rect = pygame.Rect(SCREEN_WIDTH // 2 - 200, SCREEN_HEIGHT // 2 - 130, 400, 260)
            pygame.draw.rect(game_surface, COLOR_PANEL_BG, card_rect, border_radius=16)
            pygame.draw.rect(game_surface, COLOR_PANEL_BORDER, card_rect, width=2, border_radius=16)
            # Glowing borders highlight
            pygame.draw.rect(game_surface, CYAN, (card_rect.x - 1, card_rect.y - 1, card_rect.width + 2, card_rect.height + 2), width=1, border_radius=16)

            # Paused text
            pause_title = self.font_huge.render("PAUSED", True, YELLOW)
            pause_rect = pause_title.get_rect(center=(card_rect.centerx, card_rect.y + 60))
            game_surface.blit(pause_title, pause_rect)

            res_lbl = self.font_header.render("Press 'P' or 'ESC' to Resume", True, WHITE)
            res_rect = res_lbl.get_rect(center=(card_rect.centerx, card_rect.y + 140))
            game_surface.blit(res_lbl, res_rect)

            quit_lbl = self.font_desc.render("Press 'Q' to Quit", True, (130, 137, 163))
            quit_rect = quit_lbl.get_rect(center=(card_rect.centerx, card_rect.y + 200))
            game_surface.blit(quit_lbl, quit_rect)

        elif self.state == GAME_OVER:
            # Dark dim overlay
            dim_surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            dim_surf.fill(BLACK)
            dim_surf.set_alpha(180)
            game_surface.blit(dim_surf, (0, 0))

            # Game Over Dialogue box
            card_rect = pygame.Rect(SCREEN_WIDTH // 2 - 220, SCREEN_HEIGHT // 2 - 210, 440, 420)
            pygame.draw.rect(game_surface, COLOR_PANEL_BG, card_rect, border_radius=16)
            pygame.draw.rect(game_surface, COLOR_PANEL_BORDER, card_rect, width=2, border_radius=16)
            pygame.draw.rect(game_surface, RED, (card_rect.x - 1, card_rect.y - 1, card_rect.width + 2, card_rect.height + 2), width=1, border_radius=16)

            # Title
            go_title = self.font_huge.render("GAME OVER", True, RED)
            go_rect = go_title.get_rect(center=(card_rect.centerx, card_rect.y + 55))
            game_surface.blit(go_title, go_rect)

            # End stats details
            score_lbl = self.font_desc.render("FINAL SCORE", True, (130, 137, 163))
            score_lbl_rect = score_lbl.get_rect(center=(card_rect.centerx, card_rect.y + 120))
            game_surface.blit(score_lbl, score_lbl_rect)

            score_val = self.font_value.render(f"{self.score:,}", True, CYAN)
            score_val_rect = score_val.get_rect(center=(card_rect.centerx, card_rect.y + 150))
            game_surface.blit(score_val, score_val_rect)

            # Level and lines reached side by side
            details_str = f"Level: {self.level}   |   Lines: {self.lines_cleared}"
            details_surf = self.font_header.render(details_str, True, WHITE)
            details_rect = details_surf.get_rect(center=(card_rect.centerx, card_rect.y + 210))
            game_surface.blit(details_surf, details_rect)

            # New High Score Achievement announcement
            if self.new_high_score_achieved:
                ticks = pygame.time.get_ticks()
                hs_alpha = int(127 + 127 * math.cos(ticks * 0.01))
                new_hs = self.font_header.render("★ NEW RECORD UNLOCKED ★", True, (255, 215, 0))
                
                # Fading effect for glowing victory banner
                temp_victory = pygame.Surface(new_hs.get_size(), pygame.SRCALPHA)
                temp_victory.blit(new_hs, (0, 0))
                temp_victory.set_alpha(hs_alpha)

                new_hs_rect = temp_victory.get_rect(center=(card_rect.centerx, card_rect.y + 265))
                game_surface.blit(temp_victory, new_hs_rect)
            else:
                record_str = f"Best Record: {self.high_score:,}"
                record_surf = self.font_desc.render(record_str, True, (130, 137, 163))
                record_rect = record_surf.get_rect(center=(card_rect.centerx, card_rect.y + 265))
                game_surface.blit(record_surf, record_rect)

            # Keys instructions
            restart_lbl = self.font_header.render("Press 'R' to Play Again", True, GREEN)
            restart_rect = restart_lbl.get_rect(center=(card_rect.centerx, card_rect.y + 320))
            game_surface.blit(restart_lbl, restart_rect)

            quit_lbl = self.font_desc.render("Press 'Q' to Quit", True, (130, 137, 163))
            quit_rect = quit_lbl.get_rect(center=(card_rect.centerx, card_rect.y + 370))
            game_surface.blit(quit_lbl, quit_rect)

        # Apply screen shake transformation by offsetting intermediate blit to window screen
        shake_x = 0
        shake_y = 0
        if self.screen_shake > 0:
            shake_x = random.randint(-int(self.screen_shake), int(self.screen_shake))
            shake_y = random.randint(-int(self.screen_shake), int(self.screen_shake))

        target_surface.blit(game_surface, (shake_x, shake_y))

    # --- Main Control Loop Runner ---

    def run(self):
        while True:
            # 60 FPS standard ticker
            dt = self.clock.tick(60)

            # Caps large DT lags (e.g. windows drag, loading delays)
            if dt > 100:
                dt = 16.67

            self.handle_inputs()
            self.update(dt)
            self.draw(self.screen)
            pygame.display.update()


# --- Main entry point execution block ---

def main():
    pygame.init()
    pygame.display.set_caption("NEON TETRIS")
    
    # Optional Game window icon setup
    try:
        # Create a tiny 32x32 Surface as dummy icon representation of custom Tetromino
        icon = pygame.Surface((32, 32))
        icon.fill((10, 11, 16))
        # Draw a small 2x2 yellow neon box (O piece)
        pygame.draw.rect(icon, (240, 240, 0), (8, 8, 16, 16), border_radius=4)
        pygame.display.set_icon(icon)
    except Exception:
        pass

    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    
    game = Game(screen)
    game.run()


if __name__ == "__main__":
    main()
