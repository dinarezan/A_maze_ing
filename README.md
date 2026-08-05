*This project has been created as part of the 42 curriculum by drezan and kri-*

# A_Maze_ing

## Description
**A-Maze-ing** is a Python maze generator. From a plain-text configuration
file, it generates a maze on a rectangular grid, guarantees it is fully
connected, embeds a visible **"42"** pattern made of closed-off cells, and
writes the result to a file using a compact hexadecimal wall encoding.

The maze can be generated as a *perfect* maze (exactly one path between
entry and exit) or as an *imperfect* maze (extra walls removed to create
loops and alternative paths, while never creating an open area wider than
2 cells). The result is displayed as colored ASCII art directly in the
terminal, together with a small interactive menu to regenerate the maze,
show/hide the shortest solution path, and cycle through wall colors.

The generation logic itself is packaged as a separate, reusable,
pip-installable module (`mazegen`, see below) so it can be reused in other
projects.
## Instructions
priya
### Requirements

- Python 3.10 or later
- pip
- virtualenv



### Setup and Run

````bash
# Step 1: Create the virtual environment & Install dependencies
make install

# Step 2: Run the program
make run
````

### Makefile Commands

````bash
make debug        # Run in debug mode using pdb
make clean        # Remove __pycache__ and .mypy_cache directories
make clean-venv   # Remove the virtual environment
make lint         # Execute flake8 and mypy checks
make lint-strict  # Execute mypy with the --strict flag
make build-pkg    # Compile the wheel packages
````

### Usage

````bash
python3 a_maze_ing.py config.txt
````

Upon execution, the program will present an interactive menu allowing the user to:

- Generate a new maze.
- Show or hide the solution path.
- Show maze in a different color palette.
- Animate the maze generation.
- Exit the application.

---

## Configuration File Format

The configuration file **`config.txt`** requires one **`KEY=VALUE`** per line. Lines starting with **`#`** are ignored.

````bash
WIDTH=25
HEIGHT=15
ENTRY=0,0
EXIT=24,14
OUTPUT_FILE=ouput_maze.txt
PERFECT=True
````

### Parameters

| Key         | Description            |
|-------------|------------------------|
| WIDTH       | Maze width             |
| HEIGHT      | Maze height            |
| ENTRY       | Entry point (x,y)      |
| EXIT        | Exit point (x,y)       |
| OUTPUT_FILE | Output file name       |
| PERFECT     | Only one solution path possible  |
| SEED		  | Maze reproducability via integer number |

## Algorithms

### Maze Generation — DFS
Depth-First Search (DFS) is a fundamental graph traversal algorithm that explores a graph or tree data structure as deeply as possible along each branch before backtracking to try unexplored paths. It uses a stack data structure (implicitly via recursion or explicitly via an iterative stack) and tracks visited nodes to prevent infinite loops caused by cycles.

In this application, DFS is used to generate a maze. Given a block of walls only, it choses a random direction to create a path node. A node is added into the stack. For every node, further direction is randomised and has to satisfy maze constraints. When there is no possible blocks around the current node to explore, it backtracks to the last node that had unexplored neighbours. Eventually, whole maze gets visited and paths created, so the algorithm returns to the first node, emptying the stack.
### Pathfinding — BFS
priya
## Design Choices
Maze is initialized as a class attribute: 2-dimensional array containing only 1s representing walls. DFS algorithm creates path by turning 1s into 0s. Each node's coordinates are represented as a tuple (x, y). This approach makes differentiating walls from path simple, and having a maze as a class attribute makes it accessible to all methods within the class.
DFS algorithm was chosen for maze generation because of its simplicity to write as a code.
## Reusable Module — mazegen
priya
## Maze Representation
Internally and during file exportation, each cell is encoded using a 4-bit hexadecimal value where each bit represents the presence of a wall.

| Bit         | Direction      |
|-------------|----------------|
| 0           | North          |
| 1           | East           |
| 2           | South          |
| 3           | West           |

Example:

- A (1010) -> East and West walls closed
- 3 (0011) -> Noth and East closed
- F (1111) -> All walls closed (unvisited cell).

---

### Visual Representation
priya
The maze is dynamically rendered in the terminal output utilizing:

- ASCII walls (████, █)
- ANSI colors:
    - Walls (██)
    - Entry (██)
    - Exit (empty)
    - Solution path (●)
    - "42" pattern

---
## Developer contributions
drezan:
- parsing the configuration and validation
- error handling
- maze generation algorithm
- 42 pattern
- color sets and ASCII rendering
- writing to the output file
- imperfect maze creation

kpri-: feel free to repeat same things as I if you took part in them
## Resources
Python's Path Through Mazes: A Journey of Creation and Solution (https://medium.com/@msgold/using-python-to-create-and-solve-mazes-672285723c96)
Emojis (https://getemoji.com/)
## AI Usage
priya