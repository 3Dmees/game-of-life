from config import CELL_SIZE, WIDTH, HEIGHT


class Camera:
    def __init__(self):
        self.x = 0
        self.y = 0
        self.zoom = 1.0
        self.min_zoom = 0.1
        self.max_zoom = 10.0

    def move(self, dx, dy):
        # Move less when zoomed in
        self.x += dx / self.zoom
        self.y += dy / self.zoom

    def get_effective_cell_size(self):
        return CELL_SIZE * self.zoom

    def world_to_screen(self, world_x, world_y):
        effective_cell_size = self.get_effective_cell_size()
        return (world_x - self.x) * effective_cell_size, \
               (world_y - self.y) * effective_cell_size

    def screen_to_world(self, screen_x, screen_y):
        effective_cell_size = self.get_effective_cell_size()
        # Adjust for integer division potentially
        return int(screen_x / effective_cell_size + self.x), \
            int(screen_y / effective_cell_size + self.y)

    def zoom_at_point(self, screen_x, screen_y, zoom_factor):
        effective_cell_size_before = self.get_effective_cell_size()
        world_x_before, world_y_before = self.screen_to_world(screen_x, screen_y)

        self.zoom *= zoom_factor
        self.zoom = max(self.min_zoom, min(self.max_zoom, self.zoom))  # Clamp zoom

        effective_cell_size_after = self.get_effective_cell_size()
        world_x_after, world_y_after = self.screen_to_world(screen_x, screen_y)

        # Adjust camera position to keep the point under the mouse
        self.x += (world_x_before - world_x_after)
        self.y += (world_y_before - world_y_after)

    def get_visible_world_coords(self, grid_width, grid_height):
        effective_cell_size = self.get_effective_cell_size()

        visible_cols = int(grid_width / effective_cell_size) + 2
        visible_rows = int(grid_height / effective_cell_size) + 2

        start_world_x = int(self.x)
        start_world_y = int(self.y)

        return start_world_x, start_world_y, visible_cols, visible_rows