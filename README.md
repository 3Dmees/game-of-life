[README.md](https://github.com/user-attachments/files/23376629/README.md)
# Conway's Game of Life — Python Edition
**Made by 3Dmees**

## 🧬 Overview
This project is a Python implementation of **Conway’s Game of Life**, a famous cellular automaton devised by mathematician John Conway.  
The game simulates the evolution of cells on a 2D grid based on a set of simple rules, producing complex, organic-looking patterns.

Built using **Pygame**, this version adds modular structure, user interaction, pattern loading, and grid analytics.

---

## 🚀 How to Run

### 1. Install dependencies
Make sure you have **Python 3.10+** installed.  
Then, open a terminal in the project folder and run:

```bash
pip install -r requirements.txt
```

### 2. Run the simulation
```bash
python game_of_life.py
```

### 3. Controls
| Key | Action |
|-----|--------|
| **Spacebar** | Start / Pause simulation |
| **C** | Clear grid |
| **R** | Randomize grid |
| **S** | Save current pattern |
| **L** | Load saved pattern |
| **Mouse Left Click** | Toggle a cell (alive/dead) |
| **ESC** | Exit the program |

---

## 🧩 Project Structure

```
game_of_life/
├── analytics.py        # Tracks simulation stats (generation, population, etc.)
├── camera.py           # Handles viewport, scaling, and panning
├── config.py           # Stores all configurable constants (colors, grid size, FPS...)
├── game.py             # Core game logic — rules, updates, and main loop
├── game_of_life.py     # Entry point (main script to run the simulation)
├── grid.py             # Grid and cell management, applying Conway’s rules
├── patterns.py         # Stores predefined patterns (gliders, oscillators, etc.)
├── ui.py               # Handles user interface (buttons, overlays, etc.)
└── README.md           # Project documentation
```

---

## ⚙️ How the Code Works

### `grid.py`
Defines the **grid** as a 2D list (or NumPy array) where each cell has two states: `1` (alive) or `0` (dead).  
It includes functions to count neighbors and apply Conway’s rules:
- A live cell with <2 or >3 neighbors dies (under/overpopulation)
- A dead cell with exactly 3 neighbors becomes alive (reproduction)

### `game.py`
Implements the **main game loop** and **event system**. It handles:
- Updating generations
- Rendering the grid
- Responding to user input (pause, randomize, etc.)

### `camera.py`
Controls zoom and panning over the grid for large maps.

### `analytics.py`
Records simulation statistics — total generations, population trends, FPS.

### `patterns.py`
Contains predefined configurations like **gliders**, **spaceships**, and **oscillators**.  
Useful for testing and exploring emergent behavior.

### `ui.py`
Draws user interface elements like generation counter, buttons, and overlay text.

### `config.py`
Stores settings such as window size, colors, update speed, and grid dimensions.

### `game_of_life.py`
The entry point — initializes modules, creates the main window, and starts the simulation loop.

---

## 📦 Requirements
You can create your own `requirements.txt` with:
```bash
pygame>=2.0.0
```
(Other dependencies are part of Python standard library.)

---

## 🧠 Additional Notes
- The simulation is deterministic — identical starting states always evolve the same way.  
- Supports **pattern saving/loading**, making it easy to experiment.  
- Clean modular structure allows extension (e.g. infinite grid, color modes, or statistics visualization).

---

## 🏁 Credits
**Made by 3Dmees**  
© 2025 — Released for public use under the MIT License.
