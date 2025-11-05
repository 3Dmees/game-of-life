import random

class Patterns:
    @staticmethod
    def get_random_pattern():
        patterns = [
            # Glider
            [(0,1), (1,2), (2,0), (2,1), (2,2)],
            # Lightweight spaceship
            [(0,1), (0,4), (1,0), (2,0), (3,0), (3,4), (4,0), (4,1), (4,2), (4,3)],
            # Pulsar parts
            [(0,2), (0,3), (0,4), (2,0), (2,5), (3,0), (3,5), (4,0), (4,5), (5,2), (5,3), (5,4)],
            # Random methuselah (e.g., R-pentomino)
            [(0,1), (1,0), (1,1), (1,2), (2,1)],
            # Small explosive
            [(1,0), (0,1), (2,1), (1,2), (1,3)]
        ]
        return random.choice(patterns)

    @staticmethod
    def get_seed_patterns():
        return [
            [(0,0), (1,0), (0,1), (1,1)],  # Block
            [(10,10), (11,10), (12,10)],   # Blinker
            [(20,20), (20,21), (21,22), (22,20), (22,21)],  # Glider
        ]