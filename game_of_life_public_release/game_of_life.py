import pygame
import sys
import random
import time
from pathlib import Path
from collections import deque

# ---- Configuration ----
WIDTH, HEIGHT = 1200, 800
CELL_SIZE = 6 # Base cell size
GRID_COLOR = (30, 30, 30)
UI_BG = (20, 20, 20)
FPS = 15
SAVE_FILE = Path("saved_pattern.txt")
LOG_FILE = Path("evolution_log.txt")

# Color schemes
YOUNG_COLOR = (0, 255, 100)      # Bright green for newborns
ADULT_COLOR = (100, 200, 255)    # Blue for mature cells
OLD_COLOR = (255, 150, 0)        # Orange for old cells
ANCIENT_COLOR = (255, 50, 50)    # Red for very old cells
DEAD_COLOR = (5, 5, 5)           # Almost black for dead
ACTIVITY_COLOR = (255, 255, 0)   # Yellow for high activity areas
MUTANT_COLOR = (255, 0, 255)     # Magenta for mutated cells

# ---- Initialization ----
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Eternal Game of Life - Evolution Never Stops!")
clock = pygame.time.Clock()
font = pygame.font.SysFont("consolas", 14)
small_font = pygame.font.SysFont("consolas", 12)

# Camera system for infinite world
class Camera:
    def __init__(self):
        self.x = 0
        self.y = 0
        self.zoom = 1.0
        self.min_zoom = 0.1
        self.max_zoom = 10.0

    def move(self, dx, dy):
        self.x += dx / self.zoom  # Move less when zoomed in
        self.y += dy / self.zoom

    def world_to_screen(self, world_x, world_y, effective_cell_size):
        return (world_x - self.x) * effective_cell_size, (world_y - self.y) * effective_cell_size

    def screen_to_world(self, screen_x, screen_y, effective_cell_size):
        return int(screen_x / effective_cell_size + self.x), int(screen_y / effective_cell_size + self.y)

    def zoom_at_point(self, screen_x, screen_y, zoom_factor):
        # Calculate world coordinates of the mouse before zooming
        effective_cell_size = CELL_SIZE * self.zoom
        world_x_before, world_y_before = self.screen_to_world(screen_x, screen_y, effective_cell_size)

        # Apply zoom
        self.zoom *= zoom_factor
        self.zoom = max(self.min_zoom, min(self.max_zoom, self.zoom)) # Clamp zoom

        # Calculate new world coordinates under the mouse after zooming
        effective_cell_size_after = CELL_SIZE * self.zoom
        world_x_after, world_y_after = self.screen_to_world(screen_x, screen_y, effective_cell_size_after)

        # Adjust camera position to keep the point under the mouse
        self.x += (world_x_before - world_x_after)
        self.y += (world_y_before - world_y_after)

camera = Camera()

class InfiniteGrid:
    def __init__(self):
        # Use dict to store only living cells - infinite sparse grid
        self.cells = {}  # (x, y): age
        self.activity = {}  # (x, y): activity_level
        self.mutations = {}  # (x, y): mutation_type
        self.births_this_gen = 0
        self.deaths_this_gen = 0
        self.mutations_this_gen = 0

        # Ecosystem parameters
        self.mutation_rate = 0.001  # Chance of spontaneous mutation
        self.injection_cooldown = 0
        self.population_pressure = 1000  # Target population
        self.diversity_boost = False

    def get_cell(self, x, y):
        return 1 if (x, y) in self.cells else 0

    def get_age(self, x, y):
        return self.cells.get((x, y), 0)

    def set_cell(self, x, y, alive, age=1):
        if alive:
            self.cells[(x, y)] = age
        else:
            self.cells.pop((x, y), None)
            self.activity.pop((x, y), None)
            self.mutations.pop((x, y), None)

    def get_neighbors(self, x, y):
        count = 0
        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                if dx == 0 and dy == 0:
                    continue
                if (x + dx, y + dy) in self.cells:
                    count += 1
        return count

    def get_bounds(self):
        if not self.cells:
            return 0, 0, 0, 0
        xs = [x for x, y in self.cells.keys()]
        ys = [y for x, y in self.cells.keys()]
        return min(xs), min(ys), max(xs), max(ys)

    def inject_random_pattern(self):
        """Inject interesting patterns to keep evolution going"""
        patterns = [
            # Glider
            [(0,1), (1,2), (2,0), (2,1), (2,2)],
            # Lightweight spaceship
            [(0,1), (0,4), (1,0), (2,0), (3,0), (3,4), (4,0), (4,1), (4,2), (4,3)],
            # Pulsar parts
            [(0,2), (0,3), (0,4), (2,0), (2,5), (3,0), (3,5), (4,0), (4,5), (5,2), (5,3), (5,4)],
            # Random methuselah
            [(0,0), (1,0), (1,1), (3,1), (4,1), (5,1), (6,1)],
            # Small explosive
            [(1,0), (0,1), (2,1), (1,2), (1,3)]
        ]

        pattern = random.choice(patterns)

        # Find good injection spot (away from existing activity)
        min_x, min_y, max_x, max_y = self.get_bounds()
        attempts = 50

        for _ in range(attempts):
            # Inject near edges or in empty areas
            if random.random() < 0.5:  # Near existing life
                offset_x = random.randint(min_x - 20, max_x + 20)
                offset_y = random.randint(min_y - 20, max_y + 20)
            else:  # Completely random area
                offset_x = random.randint(-200, 200)
                offset_y = random.randint(-200, 200)

            # Check if area is relatively empty
            conflicts = sum(1 for px, py in pattern if (offset_x + px, offset_y + py) in self.cells)

            if conflicts < len(pattern) * 0.3:  # Less than 30% overlap
                for px, py in pattern:
                    self.set_cell(offset_x + px, offset_y + py, True, 1)
                    # Small chance of mutation on injection
                    if random.random() < 0.1:
                        self.mutations[(offset_x + px, offset_y + py)] = "injected"
                return True
        return False

    def apply_mutations(self):
        """Apply random mutations to keep things interesting"""
        # Random cell births (cosmic rays!)
        if len(self.cells) > 0 and random.random() < 0.02:
            min_x, min_y, max_x, max_y = self.get_bounds()
            # Spawn near existing life
            for _ in range(random.randint(1, 3)):
                x = random.randint(min_x - 10, max_x + 10)
                y = random.randint(min_y - 10, max_y + 10)
                if (x, y) not in self.cells and self.get_neighbors(x, y) > 0:
                    self.set_cell(x, y, True, 1)
                    self.mutations[(x, y)] = "cosmic"
                    self.mutations_this_gen += 1

        # Spontaneous generation in barren areas
        if len(self.cells) < 50:  # Population too low
            for _ in range(5):
                x = random.randint(-50, 50)
                y = random.randint(-50, 50)
                if (x, y) not in self.cells:
                    self.set_cell(x, y, True, 1)
                    self.mutations[(x, y)] = "genesis"

    def ecosystem_management(self):
        """Manage ecosystem to prevent extinction and stagnation"""
        population = len(self.cells)

        # Population too low - emergency injection
        if population < 20:
            for _ in range(3):
                self.inject_random_pattern()
            return "Emergency population boost"

        # Population too high - let natural selection work
        elif population > 5000:
            return f"High population ({population}) - natural selection active"

        # Stagnation detection and intervention
        elif population < 100 and self.injection_cooldown <= 0:
            if random.random() < 0.3:  # 30% chance per generation
                self.inject_random_pattern()
                self.injection_cooldown = 50  # Cooldown period
                return "Pattern injection to prevent stagnation"

        if self.injection_cooldown > 0:
            self.injection_cooldown -= 1

        return None

class EternalAnalytics:
    def __init__(self, max_history=2000):
        self.generation = 0
        self.population_history = deque(maxlen=max_history)
        self.diversity_history = deque(maxlen=max_history)
        self.mutation_history = deque(maxlen=max_history)
        self.injection_history = deque(maxlen=max_history)
        self.ecosystem_events = deque(maxlen=100)
        self.total_births = 0
        self.total_deaths = 0
        self.total_mutations = 0
        self.pattern_varieties = set()

    def update(self, infinite_grid):
        population = len(infinite_grid.cells)
        mutations = infinite_grid.mutations_this_gen

        self.population_history.append(population)
        self.mutation_history.append(mutations)

        self.total_births += infinite_grid.births_this_gen
        self.total_deaths += infinite_grid.deaths_this_gen
        self.total_mutations += mutations

        # Ecosystem intervention
        event = infinite_grid.ecosystem_management()
        if event:
            self.ecosystem_events.append(f"Gen {self.generation}: {event}")

        self.generation += 1

    def get_status(self):
        if not self.population_history:
            return "Initializing"

        current_pop = self.population_history[-1]

        if current_pop == 0:
            return "Extinct (impossible in eternal mode)"
        elif current_pop < 50:
            return "Endangered"
        elif current_pop < 200:
            return "Stable"
        elif current_pop < 1000:
            return "Thriving"
        else:
            return "Overpopulated"

def next_generation(infinite_grid):
    """Compute next generation for infinite grid"""
    # Get all cells that need to be checked (living cells + their neighbors)
    cells_to_check = set()

    for x, y in infinite_grid.cells.keys():
        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                cells_to_check.add((x + dx, y + dy))

    new_cells = {}
    infinite_grid.births_this_gen = 0
    infinite_grid.deaths_this_gen = 0
    infinite_grid.mutations_this_gen = 0

    # Decay activity
    infinite_grid.activity = {pos: max(0, activity - 1)
                            for pos, activity in infinite_grid.activity.items()
                            if activity > 1}

    # Apply Conway's rules
    for x, y in cells_to_check:
        neighbors = infinite_grid.get_neighbors(x, y)
        is_alive = (x, y) in infinite_grid.cells
        current_age = infinite_grid.get_age(x, y)

        new_alive = False
        new_age = 0

        if is_alive:
            if neighbors in [2, 3]:
                new_alive = True
                new_age = current_age + 1
            else:
                infinite_grid.deaths_this_gen += 1
                infinite_grid.activity[(x, y)] = 5
        else:
            if neighbors == 3:
                new_alive = True
                new_age = 1
                infinite_grid.births_this_gen += 1
                infinite_grid.activity[(x, y)] = 5

        # Apply mutations during birth
        if new_alive and new_age == 1 and random.random() < infinite_grid.mutation_rate:
            infinite_grid.mutations[(x, y)] = "birth_mutation"
            infinite_grid.mutations_this_gen += 1

        if new_alive:
            new_cells[(x, y)] = new_age

    infinite_grid.cells = new_cells

    # Apply ecosystem interventions
    infinite_grid.apply_mutations()

def get_age_color(age, is_mutant=False):
    """Return color based on cell age and mutation status"""
    if is_mutant:
        return MUTANT_COLOR
    elif age <= 3:
        return YOUNG_COLOR
    elif age <= 10:
        return ADULT_COLOR
    elif age <= 25:
        return OLD_COLOR
    else:
        return ANCIENT_COLOR

def draw_infinite_grid(surface, infinite_grid, camera, show_age=True):
    """Draw visible portion of infinite grid"""

    effective_cell_size = CELL_SIZE * camera.zoom

    # Calculate visible world coordinates
    # The grid area is WIDTH - 300, HEIGHT - 80
    view_width = WIDTH - 300
    view_height = HEIGHT - 80

    # Number of cells visible
    visible_cols = int(view_width / effective_cell_size) + 2
    visible_rows = int(view_height / effective_cell_size) + 2

    # Top-left world coordinate currently visible
    start_world_x = int(camera.x)
    start_world_y = int(camera.y)

    # Clear visible area
    grid_rect = pygame.Rect(0, 0, view_width, view_height)
    surface.fill(DEAD_COLOR, grid_rect)

    # Draw visible cells
    for world_x in range(start_world_x - 1, start_world_x + visible_cols + 1):
        for world_y in range(start_world_y - 1, start_world_y + visible_rows + 1):

            screen_x, screen_y = camera.world_to_screen(world_x, world_y, effective_cell_size)

            # Only draw if on screen
            if -effective_cell_size <= screen_x <= view_width and -effective_cell_size <= screen_y <= view_height:
                if (world_x, world_y) in infinite_grid.cells:
                    age = infinite_grid.cells[(world_x, world_y)]
                    is_mutant = (world_x, world_y) in infinite_grid.mutations

                    if show_age:
                        color = get_age_color(age, is_mutant)
                    else:
                        color = (255, 255, 255) # Default white if age colors are off

                    pygame.draw.rect(surface, color, (screen_x, screen_y, effective_cell_size, effective_cell_size))

                # Draw activity highlights
                if (world_x, world_y) in infinite_grid.activity:
                    activity_level = infinite_grid.activity[(world_x, world_y)]
                    alpha = min(255, activity_level * 50)
                    activity_surf = pygame.Surface((effective_cell_size, effective_cell_size))
                    activity_surf.set_alpha(alpha)
                    activity_surf.fill(ACTIVITY_COLOR)
                    surface.blit(activity_surf, (screen_x, screen_y))

    # Draw grid lines for reference (only if zoomed in enough)
    if effective_cell_size > 5: # Only draw grid lines if cells are large enough
        for x_idx in range(start_world_x, start_world_x + visible_cols + 1, 5): # Every 5th world line
            screen_x, _ = camera.world_to_screen(x_idx, start_world_y, effective_cell_size)
            pygame.draw.line(surface, GRID_COLOR, (screen_x, 0), (screen_x, view_height))

        for y_idx in range(start_world_y, start_world_y + visible_rows + 1, 5): # Every 5th world line
            _, screen_y = camera.world_to_screen(start_world_x, y_idx, effective_cell_size)
            pygame.draw.line(surface, GRID_COLOR, (0, screen_y), (view_width, screen_y))

def draw_eternal_analytics(surface, analytics, infinite_grid, camera):
    """Enhanced analytics panel for eternal evolution"""
    panel_x = WIDTH - 290
    panel_width = 280

    # Background
    panel_rect = pygame.Rect(panel_x, 0, panel_width, HEIGHT - 80)
    surface.fill((15, 15, 15), panel_rect)
    pygame.draw.rect(surface, (50, 50, 50), panel_rect, 2)

    y_offset = 10

    # Title
    title = font.render("ETERNAL EVOLUTION", True, (255, 255, 255))
    surface.blit(title, (panel_x + 10, y_offset))
    y_offset += 35

    # Current stats
    population = len(infinite_grid.cells)
    oldest_cell = max(infinite_grid.cells.values()) if infinite_grid.cells else 0
    mutations = len(infinite_grid.mutations)

    # World bounds
    if infinite_grid.cells:
        min_x, min_y, max_x, max_y = infinite_grid.get_bounds()
        world_size = f"{max_x - min_x + 1}x{max_y - min_y + 1}"
    else:
        world_size = "0x0"

    stats = [
        f"Generation: {analytics.generation}",
        f"Population: {population}",
        f"Status: {analytics.get_status()}",
        f"World size: {world_size}",
        f"Births: {infinite_grid.births_this_gen}",
        f"Deaths: {infinite_grid.deaths_this_gen}",
        f"Mutations: {mutations} (+{infinite_grid.mutations_this_gen})",
        f"Oldest cell: {oldest_cell} gens",
        f"Total births: {analytics.total_births}",
        f"Total deaths: {analytics.total_deaths}",
        f"Injection cooldown: {infinite_grid.injection_cooldown}"
    ]

    for stat in stats:
        text = small_font.render(stat, True, (200, 200, 200))
        surface.blit(text, (panel_x + 10, y_offset))
        y_offset += 18

    y_offset += 10

    # Population graph
    if len(analytics.population_history) > 1:
        graph_rect = pygame.Rect(panel_x + 10, y_offset, 260, 80)
        pygame.draw.rect(surface, (30, 30, 30), graph_rect)
        pygame.draw.rect(surface, (80, 80, 80), graph_rect, 1)

        if len(analytics.population_history) > 1:
            max_pop = max(analytics.population_history) if analytics.population_history else 1
            points = []
            history_list = list(analytics.population_history)[-200:]  # Last 200 points

            for i, pop in enumerate(history_list):
                x = graph_rect.left + (i * graph_rect.width) // len(history_list)
                y = graph_rect.bottom - (pop * graph_rect.height) // max(max_pop, 1)
                points.append((x, y))

            if len(points) > 1:
                pygame.draw.lines(surface, (100, 200, 255), False, points, 2)

        graph_title = small_font.render("Population Evolution", True, (150, 150, 150))
        surface.blit(graph_title, (panel_x + 10, y_offset - 15))
        y_offset += 100

    # Camera info
    camera_info = [
        f"Camera: ({int(camera.x)}, {int(camera.y)})",
        f"Zoom: {camera.zoom:.2f}x",
        "WASD: Move camera",
        "Arrow keys: Navigate",
    ]

    for info in camera_info:
        text = small_font.render(info, True, (150, 150, 150))
        surface.blit(text, (panel_x + 10, y_offset))
        y_offset += 15

    y_offset += 15

    # Color legend
    legend_title = small_font.render("Life Forms:", True, (200, 200, 200))
    surface.blit(legend_title, (panel_x + 10, y_offset))
    y_offset += 20

    legend_items = [
        ("Newborn", YOUNG_COLOR),
        ("Adult", ADULT_COLOR),
        ("Elder", OLD_COLOR),
        ("Ancient", ANCIENT_COLOR),
        ("Mutant", MUTANT_COLOR),
        ("Activity", ACTIVITY_COLOR)
    ]

    for label, color in legend_items:
        pygame.draw.rect(surface, color, (panel_x + 10, y_offset, 12, 12))
        text = small_font.render(label, True, (180, 180, 180))
        surface.blit(text, (panel_x + 25, y_offset))
        y_offset += 16

    y_offset += 10

    # Recent ecosystem events
    if analytics.ecosystem_events:
        events_title = small_font.render("Ecosystem Events:", True, (200, 200, 200))
        surface.blit(events_title, (panel_x + 10, y_offset))
        y_offset += 20

        for event in list(analytics.ecosystem_events)[-6:]:
            display_event = event if len(event) < 38 else event[:35] + "..."
            text = small_font.render(display_event, True, (150, 255, 150))
            surface.blit(text, (panel_x + 10, y_offset))
            y_offset += 14

def draw_eternal_ui(surface, running, speed, show_age, auto_evolve):
    """Enhanced UI for eternal mode"""
    ui_rect = pygame.Rect(0, HEIGHT-80, WIDTH, 80)
    surface.fill(UI_BG, ui_rect)

    controls = [
        "SPACE: Play/Pause  R: Random Burst  I: Inject Pattern  A: Age Colors  E: Auto-Evolve",
        "WASD/Arrows: Move Camera  Mouse Wheel: Zoom  Mouse: Click to create life  UP/DOWN: Speed",
        f"Speed: {speed}/s  Age: {'ON' if show_age else 'OFF'}  Auto-Evolve: {'ON' if auto_evolve else 'OFF'}"
    ]

    for i, control in enumerate(controls):
        text = small_font.render(control, True, (180, 180, 180))
        surface.blit(text, (10, HEIGHT-75+i*18))

    # Status
    status_color = (100, 255, 100) if running else (255, 100, 100)
    status = "EVOLVING" if running else "PAUSED"
    status_text = font.render(f"Status: {status}", True, status_color)
    surface.blit(status_text, (WIDTH-150, HEIGHT-60))

    # Eternal badge
    eternal_text = small_font.render("♾️ ETERNAL MODE ♾️", True, (255, 215, 0))
    surface.blit(eternal_text, (WIDTH-150, HEIGHT-40))

# Initialize eternal world
infinite_grid = InfiniteGrid()
analytics = EternalAnalytics()

# Add initial seed patterns
patterns_to_seed = [
    [(0,0), (1,0), (0,1), (1,1)],  # Block
    [(10,10), (11,10), (12,10)],   # Blinker
    [(20,20), (20,21), (21,22), (22,20), (22,21)],  # Glider
]

for pattern in patterns_to_seed:
    for x, y in pattern:
        infinite_grid.set_cell(x, y, True, 1)

analytics.ecosystem_events.append("Gen 0: Eternal world initialized with seed patterns")

# Main eternal loop
running = True
auto_evolve = True  # Automatically inject patterns to prevent stagnation
last_update = time.time()
speed = FPS
show_age_colors = True

# Camera controls
keys_pressed = set()

print("🌟 Eternal Game of Life Started! 🌟")
print("This simulation will never truly end - watch evolution unfold forever!")

while True:
    dt = clock.tick(60) / 1000.0  # Delta time in seconds

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            print(f"Simulation ran for {analytics.generation} generations!")
            pygame.quit()
            sys.exit()
        elif event.type == pygame.KEYDOWN:
            keys_pressed.add(event.key)

            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()
            elif event.key == pygame.K_SPACE:
                running = not running
            elif event.key == pygame.K_r:
                # Random population burst
                for _ in range(10):
                    infinite_grid.inject_random_pattern()
            elif event.key == pygame.K_i:
                infinite_grid.inject_random_pattern()
            elif event.key == pygame.K_a:
                show_age_colors = not show_age_colors
            elif event.key == pygame.K_e:
                auto_evolve = not auto_evolve
            elif event.key == pygame.K_UP:
                speed = min(60, speed + 1)
            elif event.key == pygame.K_DOWN:
                speed = max(1, speed - 1)
        elif event.type == pygame.KEYUP:
            keys_pressed.discard(event.key)
        elif event.type == pygame.MOUSEWHEEL:
            # Zoom in/out with mouse wheel
            mouse_x, mouse_y = pygame.mouse.get_pos()
            if mouse_x < WIDTH - 300:  # Only zoom if mouse is over the grid area
                zoom_factor = 1.2 if event.y > 0 else 1/1.2 # Use 1/1.2 for smooth un-zoom
                camera.zoom_at_point(mouse_x, mouse_y, zoom_factor)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            # Convert mouse pos to world coordinates
            if event.pos[0] < WIDTH - 300:  # Not in UI panel
                effective_cell_size = CELL_SIZE * camera.zoom
                world_x, world_y = camera.screen_to_world(event.pos[0], event.pos[1], effective_cell_size)
                current_state = infinite_grid.get_cell(world_x, world_y)
                infinite_grid.set_cell(world_x, world_y, not current_state, 1)

    # Camera movement
    camera_speed = 5
    # The camera movement should also be scaled by zoom to feel natural
    if pygame.K_w in keys_pressed or pygame.K_UP in keys_pressed:
        camera.move(0, -camera_speed)
    if pygame.K_s in keys_pressed or pygame.K_DOWN in keys_pressed:
        camera.move(0, camera_speed)
    if pygame.K_a in keys_pressed or pygame.K_LEFT in keys_pressed:
        camera.move(-camera_speed, 0)
    if pygame.K_d in keys_pressed or pygame.K_RIGHT in keys_pressed:
        camera.move(camera_speed, 0)

    # Update simulation
    now = time.time()
    if running and (now - last_update) >= (1.0 / speed):
        next_generation(infinite_grid)
        analytics.update(infinite_grid)
        
        # Auto-evolution system
        if auto_evolve and analytics.generation % 100 == 0:  # Every 100 generations
            if len(infinite_grid.cells) < 500:  # Keep it interesting
                infinite_grid.inject_random_pattern()
                analytics.ecosystem_events.append(f"Gen {analytics.generation}: Auto-evolution injection")
        
        last_update = now

    # Draw everything
    screen.fill((0, 0, 0))
    draw_infinite_grid(screen, infinite_grid, camera, show_age_colors)
    draw_eternal_analytics(screen, analytics, infinite_grid, camera)
    draw_eternal_ui(screen, running, speed, show_age_colors, auto_evolve)
    
    pygame.display.flip()