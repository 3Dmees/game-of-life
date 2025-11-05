import pygame

# ---- Configuration ----
WIDTH, HEIGHT = 1200, 800
CELL_SIZE = 6 # Base cell size
GRID_COLOR = (30, 30, 30)
UI_BG = (20, 20, 20)
FPS = 15

# Color schemes
YOUNG_COLOR = (0, 255, 100)      # Bright green for newborns
ADULT_COLOR = (100, 200, 255)    # Blue for mature cells
OLD_COLOR = (255, 150, 0)        # Orange for old cells
ANCIENT_COLOR = (255, 50, 50)    # Red for very old cells
DEAD_COLOR = (5, 5, 5)           # Almost black for dead
ACTIVITY_COLOR = (255, 255, 0)   # Yellow for high activity areas
MUTANT_COLOR = (255, 0, 255)     # Magenta for mutated cells

# Paths (not strictly config, but related to global settings)
SAVE_FILE = "saved_pattern.txt"
LOG_FILE = "evolution_log.txt"

# UI Font
pygame.font.init()
FONT = pygame.font.SysFont("consolas", 14)
SMALL_FONT = pygame.font.SysFont("consolas", 12)