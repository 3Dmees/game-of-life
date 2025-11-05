from collections import deque


class EternalAnalytics:
    def __init__(self, max_history=2000):
        self.generation = 0
        self.population_history = deque(maxlen=max_history)
        self.mutation_history = deque(maxlen=max_history)
        self.ecosystem_events = deque(maxlen=100)
        self.total_births = 0
        self.total_deaths = 0
        self.total_mutations = 0

    def update(self, infinite_grid):
        population = len(infinite_grid.cells)
        mutations = infinite_grid.mutations_this_gen

        self.population_history.append(population)
        self.mutation_history.append(mutations)

        self.total_births += infinite_grid.births_this_gen
        self.total_deaths += infinite_grid.deaths_this_gen
        self.total_mutations += mutations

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