import random
from patterns import Patterns
from config import YOUNG_COLOR, ADULT_COLOR, OLD_COLOR, ANCIENT_COLOR, MUTANT_COLOR, ACTIVITY_COLOR, DEAD_COLOR, \
    GRID_COLOR

import pygame


class InfiniteGrid:
    def __init__(self):
        self.cells = {}  # (x, y): age
        self.activity = {}  # (x, y): activity_level (for visual effects)
        self.mutations = {}  # (x, y): mutation_type (for visual effects)
        self.births_this_gen = 0
        self.deaths_this_gen = 0
        self.mutations_this_gen = 0

        # Ecosystem parameters
        self.mutation_rate = 0.0005  # SUMAŽINTA: Chance of spontaneous mutation (buvo 0.001)
        self.injection_cooldown = 100  # PADIDINTA: Cooldown period for pattern injection (buvo 50)
        # Kuo didesnis skaičius, tuo rečiau injekuojama.
        self.spontaneous_birth_chance = 0.01  # SUMAŽINTA: Chance of cosmic rays (buvo 0.02)
        self.low_population_threshold = 75  # PADIDINTA: Threshold for spontaneous generation (buvo 50)

    def get_cell(self, x, y):
        return 1 if (x, y) in self.cells else 0

    def get_age(self, x, y):
        return self.cells.get((x, y), 0)

    def set_cell(self, x, y, alive, age=1):
        if alive:
            self.cells[(x, y)] = age
        else:
            self.cells.pop((x, y), None)
            self.activity.pop((x, y), None)  # Clear activity/mutation for dead cells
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
        xs = [x for x, _ in self.cells.keys()]
        ys = [y for _, y in self.cells.keys()]
        return min(xs), min(ys), max(xs), max(ys)

    def inject_pattern(self, pattern, offset_x=0, offset_y=0):
        for px, py in pattern:
            self.set_cell(offset_x + px, offset_y + py, True, 1)
            # Small chance of mutation on injection, reduced slightly
            if random.random() < 0.05:  # Buvo 0.1
                self.mutations[(offset_x + px, offset_y + py)] = "injected"

    def inject_random_pattern_strategically(self):
        """Inject interesting patterns to keep evolution going"""
        pattern = Patterns.get_random_pattern()

        min_x, min_y, max_x, max_y = self.get_bounds()
        attempts = 50

        for _ in range(attempts):
            # Inject near edges or in empty areas
            if random.random() < 0.5 and self.cells:  # Only if there's existing life
                offset_x = random.randint(min_x - 20, max_x + 20)
                offset_y = random.randint(min_y - 20, max_y + 20)
            else:  # Completely random area if no existing life or randomly chosen
                offset_x = random.randint(-200, 200)
                offset_y = random.randint(-200, 200)

            # Check if area is relatively empty
            conflicts = sum(1 for px, py in pattern if (offset_x + px, offset_y + py) in self.cells)

            if conflicts < len(pattern) * 0.3:  # Less than 30% overlap
                self.inject_pattern(pattern, offset_x, offset_y)
                return True
        return False

    def apply_mutations(self):
        """Apply random mutations to keep things interesting"""
        # Random cell births (cosmic rays!)
        if len(self.cells) > 0 and random.random() < self.spontaneous_birth_chance:
            min_x, min_y, max_x, max_y = self.get_bounds()
            for _ in range(random.randint(1, 2)):  # Randomly inject 1 or 2 cells (buvo 1-3)
                x = random.randint(min_x - 10, max_x + 10)
                y = random.randint(min_y - 10, max_y + 10)
                if (x, y) not in self.cells and self.get_neighbors(x, y) > 0:
                    self.set_cell(x, y, True, 1)
                    self.mutations[(x, y)] = "cosmic"
                    self.mutations_this_gen += 1

        # Spontaneous generation in barren areas
        if len(self.cells) < self.low_population_threshold:  # Population too low
            for _ in range(3):  # Inject 3 cells (buvo 5)
                x = random.randint(-50, 50)
                y = random.randint(-50, 50)
                if (x, y) not in self.cells:
                    self.set_cell(x, y, True, 1)
                    self.mutations[(x, y)] = "genesis"
                    self.mutations_this_gen += 1

    def ecosystem_management(self):
        """Manage ecosystem to prevent extinction and stagnation"""
        population = len(self.cells)
        event_message = None

        if population < 20:  # Emergency injection if population is very low
            for _ in range(2):  # Slightly less aggressive emergency (buvo 3)
                self.inject_random_pattern_strategically()
            event_message = "Emergency population boost"

        # Stagnation prevention: Only inject if population is relatively low AND cooldown is over
        elif population < 150 and self.injection_cooldown <= 0:  # PADIDINTAS slenkstis (buvo 100)
            if random.random() < 0.2:  # SUMAŽINTA: 20% chance per generation (buvo 30%)
                self.inject_random_pattern_strategically()
                self.injection_cooldown = 100  # Cooldown period
                event_message = "Pattern injection to prevent stagnation"

        if self.injection_cooldown > 0:
            self.injection_cooldown -= 1

        return event_message

    def next_generation(self):
        """Compute next generation for infinite grid"""
        cells_to_check = set()
        for x, y in self.cells.keys():
            for dx in [-1, 0, 1]:
                for dy in [-1, 0, 1]:
                    cells_to_check.add((x + dx, y + dy))

        new_cells = {}
        self.births_this_gen = 0
        self.deaths_this_gen = 0
        self.mutations_this_gen = 0  # Reset generation specific mutation count

        # Decay activity
        self.activity = {pos: max(0, activity - 1)
                         for pos, activity in self.activity.items()
                         if activity > 1}

        for x, y in cells_to_check:
            neighbors = self.get_neighbors(x, y)
            is_alive = (x, y) in self.cells
            current_age = self.get_age(x, y)

            new_alive = False
            new_age = 0

            if is_alive:
                if neighbors in [2, 3]:
                    new_alive = True
                    new_age = current_age + 1
                else:
                    self.deaths_this_gen += 1
                    self.activity[(x, y)] = 5  # Mark for activity
            else:
                if neighbors == 3:
                    new_alive = True
                    new_age = 1
                    self.births_this_gen += 1
                    self.activity[(x, y)] = 5  # Mark for activity

            # Apply mutations during birth
            if new_alive and new_age == 1 and random.random() < self.mutation_rate:
                self.mutations[(x, y)] = "birth_mutation"
                self.mutations_this_gen += 1

            if new_alive:
                new_cells[(x, y)] = new_age

        self.cells = new_cells
        self.apply_mutations()  # Apply additional random mutations

    def draw(self, surface, camera, show_age_colors, grid_area_width, grid_area_height):
        """Draw visible portion of infinite grid"""
        effective_cell_size = camera.get_effective_cell_size()
        start_world_x, start_world_y, visible_cols, visible_rows = \
            camera.get_visible_world_coords(grid_area_width, grid_area_height)

        # Clear visible area
        grid_rect = pygame.Rect(0, 0, grid_area_width, grid_area_height)
        surface.fill(DEAD_COLOR, grid_rect)

        # Draw visible cells
        for world_x in range(start_world_x - 1, start_world_x + visible_cols + 1):
            for world_y in range(start_world_y - 1, start_world_y + visible_rows + 1):

                screen_x, screen_y = camera.world_to_screen(world_x, world_y)

                # Only draw if on screen
                if -effective_cell_size <= screen_x <= grid_area_width and \
                        -effective_cell_size <= screen_y <= grid_area_height:

                    if (world_x, world_y) in self.cells:
                        age = self.cells[(world_x, world_y)]
                        is_mutant = (world_x, world_y) in self.mutations

                        if show_age_colors:
                            color = self._get_age_color(age, is_mutant)
                        else:
                            color = (255, 255, 255)  # Default white if age colors are off

                        pygame.draw.rect(surface, color, (screen_x, screen_y, effective_cell_size, effective_cell_size))

                    # Draw activity highlights
                    if (world_x, world_y) in self.activity:
                        activity_level = self.activity[(world_x, world_y)]
                        alpha = min(255, activity_level * 50)
                        activity_surf = pygame.Surface((effective_cell_size, effective_cell_size))
                        activity_surf.set_alpha(alpha)
                        activity_surf.fill(ACTIVITY_COLOR)
                        surface.blit(activity_surf, (screen_x, screen_y))

        # Draw grid lines for reference (only if zoomed in enough)
        if effective_cell_size > 5:
            for x_idx in range(start_world_x, start_world_x + visible_cols + 1, 5):
                screen_x, _ = camera.world_to_screen(x_idx, start_world_y)
                pygame.draw.line(surface, GRID_COLOR, (screen_x, 0), (screen_x, grid_area_height))

            for y_idx in range(start_world_y, start_world_y + visible_rows + 1, 5):
                _, screen_y = camera.world_to_screen(start_world_x, y_idx)
                pygame.draw.line(surface, GRID_COLOR, (0, screen_y), (grid_area_width, screen_y))

    def _get_age_color(self, age, is_mutant=False):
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