import pygame
from config import WIDTH, HEIGHT, UI_BG, FONT, SMALL_FONT, YOUNG_COLOR, ADULT_COLOR, OLD_COLOR, ANCIENT_COLOR, \
    MUTANT_COLOR, ACTIVITY_COLOR


class UserInterface:
    def __init__(self):
        # UI panel dimensions
        self.panel_width = 300
        self.grid_area_width = WIDTH - self.panel_width
        self.ui_height = 80
        self.grid_area_height = HEIGHT - self.ui_height

    def draw_analytics_panel(self, surface, analytics, infinite_grid, camera):
        panel_x = self.grid_area_width + 10  # 10px padding from grid area
        panel_width = self.panel_width - 20  # 10px padding on each side

        panel_rect = pygame.Rect(panel_x - 10, 0, self.panel_width, self.grid_area_height)
        surface.fill((15, 15, 15), panel_rect)
        pygame.draw.rect(surface, (50, 50, 50), panel_rect, 2)

        y_offset = 10

        title = FONT.render("ETERNAL EVOLUTION", True, (255, 255, 255))
        surface.blit(title, (panel_x + 10, y_offset))
        y_offset += 35

        population = len(infinite_grid.cells)
        oldest_cell = max(infinite_grid.cells.values()) if infinite_grid.cells else 0
        mutations = len(infinite_grid.mutations)

        min_x, min_y, max_x, max_y = infinite_grid.get_bounds()
        world_size = f"{max_x - min_x + 1}x{max_y - min_y + 1}" if infinite_grid.cells else "0x0"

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
            text = SMALL_FONT.render(stat, True, (200, 200, 200))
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
                history_list = list(analytics.population_history)[-200:]

                for i, pop in enumerate(history_list):
                    x = graph_rect.left + (i * graph_rect.width) // len(history_list)
                    y = graph_rect.bottom - (pop * graph_rect.height) // max(max_pop, 1)
                    points.append((x, y))

                if len(points) > 1:
                    pygame.draw.lines(surface, (100, 200, 255), False, points, 2)

            graph_title = SMALL_FONT.render("Population Evolution", True, (150, 150, 150))
            surface.blit(graph_title, (panel_x + 10, y_offset - 15))
            y_offset += 100

        # Camera info
        camera_info = [
            f"Camera: ({int(camera.x)}, {int(camera.y)})",
            f"Zoom: {camera.zoom:.2f}x",
            "WASD: Move camera",
            # "Arrow keys: Navigate", # Išimta
        ]

        for info in camera_info:
            text = SMALL_FONT.render(info, True, (150, 150, 150))
            surface.blit(text, (panel_x + 10, y_offset))
            y_offset += 15

        y_offset += 15

        # Color legend
        legend_title = SMALL_FONT.render("Life Forms:", True, (200, 200, 200))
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
            text = SMALL_FONT.render(label, True, (180, 180, 180))
            surface.blit(text, (panel_x + 25, y_offset))
            y_offset += 16

        y_offset += 10

        # Recent ecosystem events
        if analytics.ecosystem_events:
            events_title = SMALL_FONT.render("Ecosystem Events:", True, (200, 200, 200))
            surface.blit(events_title, (panel_x + 10, y_offset))
            y_offset += 20

            for event in list(analytics.ecosystem_events)[-6:]:
                display_event = event if len(event) < 38 else event[:35] + "..."
                text = SMALL_FONT.render(display_event, True, (150, 255, 150))
                surface.blit(text, (panel_x + 10, y_offset))
                y_offset += 14

    def draw_control_panel(self, surface, running, speed, show_age, auto_evolve):
        ui_rect = pygame.Rect(0, self.grid_area_height, WIDTH, self.ui_height)
        surface.fill(UI_BG, ui_rect)

        controls = [
            "SPACE: Play/Pause  R: Random Burst  I: Inject Pattern  A: Age Colors  E: Auto-Evolve",
            "WASD: Move Camera  Mouse Wheel: Zoom  Mouse: Click to create life  UP/DOWN Arrow: Speed",  # Atnaujinta
            f"Speed: {speed}/s  Age: {'ON' if show_age else 'OFF'}  Auto-Evolve: {'ON' if auto_evolve else 'OFF'}"
        ]

        for i, control in enumerate(controls):
            text = SMALL_FONT.render(control, True, (180, 180, 180))
            surface.blit(text, (10, self.grid_area_height + 5 + i * 18))

        # Status
        status_color = (100, 255, 100) if running else (255, 100, 100)
        status = "EVOLVING" if running else "PAUSED"
        status_text = FONT.render(f"Status: {status}", True, status_color)
        surface.blit(status_text, (WIDTH - 150, self.grid_area_height + 20))

        # Eternal badge
        eternal_text = SMALL_FONT.render("♾️ ETERNAL MODE ♾️", True, (255, 215, 0))
        surface.blit(eternal_text, (WIDTH - 150, self.grid_area_height + 40))