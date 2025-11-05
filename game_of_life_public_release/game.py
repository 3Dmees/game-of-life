import pygame
import sys
import time
from pathlib import Path

from config import WIDTH, HEIGHT, FPS
from camera import Camera
from grid import InfiniteGrid
from analytics import EternalAnalytics
from patterns import Patterns
from ui import UserInterface


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Eternal Game of Life - Evolution Never Stops!")
        self.clock = pygame.time.Clock()

        self.camera = Camera()
        self.infinite_grid = InfiniteGrid()
        self.analytics = EternalAnalytics()
        self.ui = UserInterface()  # UI handler

        self.running = True
        self.auto_evolve = True
        self.last_update = time.time()
        self.speed = FPS
        self.show_age_colors = True
        self.keys_pressed = set()

        self._initialize_world()

    def _initialize_world(self):
        for pattern in Patterns.get_seed_patterns():
            self.infinite_grid.inject_pattern(pattern)
        self.analytics.ecosystem_events.append("Gen 0: Eternal world initialized with seed patterns")

        print("🌟 Eternal Game of Life Started! 🌟")
        print("This simulation will never truly end - watch evolution unfold forever!")

    def _handle_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                self.keys_pressed.add(event.key)
                self._handle_keydown(event.key)
            elif event.type == pygame.KEYUP:
                self.keys_pressed.discard(event.key)
            elif event.type == pygame.MOUSEWHEEL:
                mouse_x, mouse_y = pygame.mouse.get_pos()
                if mouse_x < self.ui.grid_area_width:  # Only zoom if mouse is over the grid area
                    zoom_factor = 1.2 if event.y > 0 else 1 / 1.2
                    self.camera.zoom_at_point(mouse_x, mouse_y, zoom_factor)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.pos[0] < self.ui.grid_area_width:
                    world_x, world_y = self.camera.screen_to_world(event.pos[0], event.pos[1])
                    current_state = self.infinite_grid.get_cell(world_x, world_y)
                    self.infinite_grid.set_cell(world_x, world_y, not current_state, 1)

    def _handle_keydown(self, key):
        if key == pygame.K_ESCAPE:
            self.running = False
        elif key == pygame.K_SPACE:
            self.running = not self.running
        elif key == pygame.K_r:
            for _ in range(10):  # Random burst of patterns
                self.infinite_grid.inject_random_pattern_strategically()
        elif key == pygame.K_i:
            self.infinite_grid.inject_random_pattern_strategically()
        elif key == pygame.K_b:
            self.show_age_colors = not self.show_age_colors
        elif key == pygame.K_e:
            self.auto_evolve = not self.auto_evolve
        # Rodyklių klavišai dabar tik greičiui
        elif key == pygame.K_UP:  # Greitis aukštyn
            self.speed = min(60, self.speed + 1)
        elif key == pygame.K_DOWN:  # Greitis žemyn
            self.speed = max(1, self.speed - 1)
        # Kairėn/Dešinėn rodyklės dabar nenaudojamos
        # elif key == pygame.K_LEFT:
        #     pass
        # elif key == pygame.K_RIGHT:
        #     pass

    def _update_camera(self):
        camera_move_speed = 5
        # WASD klavišai tik kameros valdymui
        if pygame.K_w in self.keys_pressed:
            self.camera.move(0, -camera_move_speed)
        if pygame.K_s in self.keys_pressed:
            self.camera.move(0, camera_move_speed)
        if pygame.K_a in self.keys_pressed:
            self.camera.move(-camera_move_speed, 0)
        if pygame.K_d in self.keys_pressed:
            self.camera.move(camera_move_speed, 0)
        # Rodyklių klavišai nebejudina kameros
        # if pygame.K_UP in self.keys_pressed:
        #     self.camera.move(0, -camera_move_speed)
        # if pygame.K_DOWN in self.keys_pressed:
        #     self.camera.move(0, camera_move_speed)
        # if pygame.K_LEFT in self.keys_pressed:
        #     self.camera.move(-camera_move_speed, 0)
        # if pygame.K_RIGHT in self.keys_pressed:
        #     self.camera.move(camera_move_speed, 0)

    def _update_simulation(self):
        now = time.time()
        if self.running and (now - self.last_update) >= (1.0 / self.speed):
            self.infinite_grid.next_generation()
            self.analytics.update(self.infinite_grid)

            # Auto-evolution system
            if self.auto_evolve and self.analytics.generation % 100 == 0:
                # Automatiškai įterpti tik jei populiacija nėra per didelė
                if len(self.infinite_grid.cells) < 1000:  # Slightly higher threshold
                    if self.infinite_grid.inject_random_pattern_strategically():
                        self.analytics.ecosystem_events.append(
                            f"Gen {self.analytics.generation}: Auto-evolution injection")

            self.last_update = now

    def _draw_elements(self):
        self.screen.fill((0, 0, 0))  # Clean screen

        # Draw grid
        self.infinite_grid.draw(self.screen, self.camera, self.show_age_colors,
                                self.ui.grid_area_width, self.ui.grid_area_height)

        # Draw UI
        self.ui.draw_analytics_panel(self.screen, self.analytics, self.infinite_grid, self.camera)
        self.ui.draw_control_panel(self.screen, self.running, self.speed, self.show_age_colors, self.auto_evolve)

        pygame.display.flip()

    def run(self):
        while self.running:
            self._handle_input()
            self._update_camera()
            self._update_simulation()
            self._draw_elements()
            self.clock.tick(60)  # Limit overall FPS for the game loop

        print(f"Simulation ran for {self.analytics.generation} generations!")
        pygame.quit()
        sys.exit()