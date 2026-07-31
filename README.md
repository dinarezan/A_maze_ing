*This project has been created as part of the 42 curriculum by drezan and kri-*

# A_Maze_ing

## Description

## Instructions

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

### Pathfinding — BFS

## Design Choices

## Reusable Module — mazegen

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

The maze is dynamically rendered in the terminal output utilizing:

- ASCII walls (████, █)
- ANSI colors:
    - Walls (██)
    - Entry (██)
    - Exit (empty)
    - Solution path (●)
    - "42" pattern

---
## Project management

## Resources

## AI Usage