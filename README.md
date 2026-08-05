*This project has been created as part of the 42 curriculum by drezan and kri-*

# A_Maze_ing
![Project development timeline](maze.png)


## Description
**A-Maze-ing** is a Python maze generator. From a plain-text configuration file, it generates a maze on a rectangular grid, guarantees it is fully connected, embeds a visible **"42"** pattern made of closed-off cells, and writes the result to a file using a compact hexadecimal wall encoding.

The maze can be generated as a *perfect* maze (exactly one path between entry and exit) or as an *imperfect* maze (extra walls removed to create loops and alternative paths, while never creating an open area wider than 2 cells). The result is displayed as colored ASCII art directly in the terminal, together with a small interactive menu to regenerate the maze, show/hide the shortest solution path, and cycle through wall colors.

The generation logic itself is packaged as a separate, reusable, pip-installable module (`mazegen`, see below) so it can be reused in other projects.

### Project structure

The project is structured as follows:

````text
A-maze-ing/
├── mazegen/
│   ├── __init__.py
│   ├── colors.py
│   ├── maze_generator.py
│   └── validator.py
|
├── .gitignore
├── a_maze_ing.py
├── config.txt
├── Makefile
├── mazegen-1.0.0-py3-none-any.whl
├── mazegen-1.0.0-tar.gz
├── pyproject.toml
├── README.md
└── requirements.txt

````

## Instructions

### Requirements

- Python 3.10 or later
- pip
- virtualenv

### Makefile Commands

````bash
make install      # Create the virtual environment & Install dependencies
make run          # Run the program
make debug        # Run in debug mode using pdb
make lint         # Execute flake8 and mypy checks
make lint-strict  # Execute mypy with the --strict flag
make build-pkg    # Build the python packages (.whl and .tar.gz)
make test-pkg     # Test the .whl package in a separate test environment
make install-pkg  # Install the .whl pkg into main development virtual environment
make clean-venv   # Remove the virtual environment
make clean-pkg    # Remove the directories created during package build
make clean        # Remove mypy and pycache directories, venv and package directories
````

### Usage - Setup and run

````bash
# Step 1: Create the virtual environment & Install dependencies from requirements.txt
make install

# Step 2: Run the program
make run
````

The above make commands expand to:

````bash
python3 -m venv mazeenv
mazeenv/bin/python3 -m pip install --upgrade pip
mazeenv/bin/python3 -m pip install -r requirements.txt

mazeenv/bin/python3 a_maze_ing.py config.txt
````

Upon execution, the program will present am maze with an interactive menu allowing the user to:

        1 - Re-generate a new maze
        2 - Show/hide path from entry to exit
        3 - Change maze color set
        4 - Animation on/off
        q - Quit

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

### Maze Generation

Depth-First Search (DFS) is a fundamental graph traversal algorithm that explores a graph or tree data structure as deeply as possible along each branch before backtracking to try unexplored paths. It uses a stack data structure (implicitly via recursion or explicitly via an iterative stack) and tracks visited nodes to prevent infinite loops caused by cycles.

In this application, DFS is used to generate a maze. Given a block of walls only, it choses a random direction to create a path node. A node is added into the stack. For every node, further direction is randomised and has to satisfy maze constraints. When there is no possible blocks around the current node to explore, it backtracks to the last node that had unexplored neighbours. Eventually, whole maze gets visited and paths created, so the algorithm returns to the first node, emptying the stack.

### Pathfinding

The main goal while solving the maze was to find the shortest path from entry to exit. There are several algorithms originating from graph theory to solve a maze. Since the maze is unweighted, i.e., the cost of moving from an open cell to the adjacent one is always the same 1 unit, the breath-first search (BFS) algorithm has been used to find the shortest path. 

BFS uses Queue data structure to visit cells in increasing distance order from the start until the finish is reached. Each visited cell needs to keep track of its distance from the start or which adjacent cell nearer to the start caused it to be added to the queue. When the finish location is found, follow the path of cells backwards to the start, which is the shortest path. 


## Design Choices
- Maze is initialized as a class attribute: 2-dimensional array containing only 1s representing walls. DFS algorithm creates path by turning 1s into 0s. Each node's coordinates are represented as a tuple (x, y). This approach makes differentiating walls from path simple, and having a maze as a class attribute makes it accessible to all methods within the class.
- Depth-First Search (DFS): Algorithm was chosen for maze generation because of its simplicity to write as a code.

- Breadth-First Search (BFS): Selected for the solver due to its absolute mathematical guarantee of finding the shortest path in an unweighted graph.

## Reusable Module — mazegen
The maze generation and solving logic is separated into a reusable Python package called mazegen.
The reusable package also includes color sets used during Maze rendering and input validation logic

```
mazegen                                 
├── __init__.py 
├── colors.py
├── maze_generator.py
└── validator.py
```

Flow of packaging is as follows:

```
Python source code in mazegen
			│
			▼
	pyproject.toml
			│
			▼
	python3 -m build
			│
			▼
	dist/
	├── mazegen-1.0.0.tar.gz
	└── mazegen-1.0.0-py3-none-any.whl
```

### Build the package

````bash
# Command to build the package
make build-pkg
````

`python -m build` is the build frontend. It reads `pyproject.toml` and asks the configured build backend, in this case Setuptools, to create an source distribution (.tar.gz) and a wheel/built distribution (.whl).

### Test the wheel

````bash
# Create a completely separate temporary environment and test the wheel there
make test-pkg
````

### Install the wheel

````bash
# Installs the wheel into our main development virtual environment
make install-pkg
````
---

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

- ASCII blocks  (░░, ▒▒, ░░)
- ANSI colors (refer `colors.py`)
- Emojies (🐥,💣,🦩,🐹,🔑,🐇,🐢,🐛,💥,🪷 ,🧀,🔒,🥕,🏁, 🧱, 🔹,🔸,💦, ☁️)

---

## Team and Project Management

Development began with input validation and maze generation, followed by the implementation of the maze-solving functionality and build system configuration. Output rendering and visualization were continuously refined throughout the project. As the codebase matured, support for seed values and imperfect maze generation was introduced. Finally, the overall design was restructured, remaining bugs were resolved, and the project was packaged as a reusable Python package.

### Developer contributions
drezan:
- Parsing the configuration and validation
- Error handling
- Maze generation algorithm
- 42 pattern
- Color sets and ASCII rendering
- Writing to the output file
- Imperfect maze creation

kri-: 
- Maze solution and Path directions
- Color sets and ASCII rendering
- Build sysyem configuration (Makefile) 
- Project packaging configuration (pyproject.toml, .whl)
- Writing to the output file

### External Tools

- `Flake8`: Python syntax control.
- `Mypy`: Python arguments and types checker.
- `NumPy` : Library to manage Maze coordinates in the form of arrays.
- `Pydantic`: Used to validate data from config file.
- `retry`: Provides retry decorators/functions. Used to retry imperfect maze generation.
- `types-retry` : Type stubs for retry, mainly for mypy
- `typing-extensions` : Newer typing features for older Python versions
- `build` : Required for building package


## Resources
[Python's Path Through Mazes: A Journey of Creation and Solution](https://medium.com/@msgold/using-python-to-create-and-solve-mazes-672285723c96)<br/>
[Emojis](https://getemoji.com/)
[Maze emojis](https://emojicombos.com/puzzle-maze)<br/>
[Maze-solving algorithm](https://en.wikipedia.org/wiki/Maze-solving_algorithm)<br/>
[42-A-maze-ing](https://github.com/Matias171314/42-A-Maze-ing/blob/main/mazegen/maze_generator.py)<br/>
[Building Python Packages](https://medium.com/@ebimsv/building-python-packages-07fbfbb959a9)<br/>
[Package and Module Names](https://peps.python.org/pep-0008/#package-and-module-names)

## AI Usage
ChatGPT was used to :
- understand python language concepts like collections.dequeue, Numpy array, queue.Queue & python packages
- convert logical maze coordinates to numpy array coordinates
- try out different ANSCI color codes for maze color palette
- derive test case for testing the generated Python wheel
- solve git merge issues between local branch and origin/master
