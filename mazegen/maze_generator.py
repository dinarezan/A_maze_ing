from .colors import Colors
import numpy as np
from typing import Any
from numpy import ndarray
from collections import deque
from retry import retry
import random
import time
import sys
import subprocess


class MazeGenerator:
    def __init__(self, config: dict[str, Any]) -> None:
        """
        Initialize a maze generator object.

        Keyword arguments:

        config: dictionary containing maze parameters(width, height, entry,
        exit, output_file, seed, perfect)
        """
        self.height = config['width']
        self.width = config['height']
        self.entry = config['entry']
        self.exit = config['exit']
        self.output_file = config['output_file']
        self.seed = config['seed']
        self.perfect = config['perfect']
        self.maze = np.ones((self.width * 2 + 1, self.height * 2 + 1),
                            dtype=np.int8)
        self.new_pattern = False
        self.animation = False
        self.stages: list[ndarray[tuple[int, int], np.dtype[np.int8]]] = []
        self.pattern: list[tuple[int, int]] = []
        self.path_positions: set[tuple[int, int]] = set()
        self.path_directions: str
        self.show_path: bool = False
        self.colors = Colors()
        self.color_set = self.colors.change_color_set()

    def change_color_set(self) -> None:
        """Rotates through 6 color sets. Switches to the next one."""
        self.color_set = self.colors.change_color_set()

    def animation_on_off(self) -> None:
        """Alternate animation on and off.
        Process of maze creation gets animated when on.
        """
        if self.animation is False:
            self.animation = True
            self.show_path = False
        else:
            self.animation = False

    def show_or_hide_path(self) -> None:
        """Shows maze solution path if hidden, hides it if shown."""
        if self.show_path is True:
            self.show_path = False
        else:
            self.show_path = True
            self.animation = False

    def create_42_pattern(self) -> None:
        """Creates 42 pattern in the middle of the maze.
        Does not create a pattern if maze dimensions don't allow it.
        """
        if self.maze.shape[1] <= 17 or self.maze.shape[0] <= 13:
            return

        i, j = self.maze.shape[0] // 2, self.maze.shape[1] // 2
        if i % 2 == 0:
            i += 1
        if j % 2 == 0:
            j += 1
        for k in range(-3, 4):
            if k != 0:
                self.pattern.append((i, j + k * 2))
        for k in range(1, 4):
            self.pattern.append((i + 4, j + k * 2))
            self.pattern.append((i - 4, j + k * 2))
        self.pattern.append((i - 2, j - 6))
        self.pattern.append((i - 4, j - 6))
        self.pattern.append((i - 2, j - 2))
        self.pattern.append((i - 4, j - 2))
        self.pattern.append((i + 2, j - 2))
        self.pattern.append((i + 4, j - 2))
        self.pattern.append((i + 2, j + 2))
        self.pattern.append((i - 2, j + 6))
        for x, y in self.pattern:
            self.maze[x, y] = 0

    def create_maze(self) -> None:
        """
        Generates a maze as a 2-dimensional array of ones and zeros,
        representing walls and passages, respectively.

        Does not return it, but keeps it as a class attribute easily
        accessible to other methods.\n
        To get the maze structure, as well as solution, refer to
        method output_to_file().
        """
        self.maze = np.ones((self.width * 2 + 1, self.height * 2 + 1),
                            dtype=np.int8)
        self.stages.clear()
        self.create_42_pattern()
        self.stages.append(self.maze.copy())
        if not self.pattern:
            print("Maze size doesn't allow '42' pattern in the middle.")
        if (2 * self.entry[1] + 1, 2 * self.entry[0] + 1) in self.pattern:
            print("'42' pattern omitted beacuse the entry \
                  coordinates interferred")
            self.maze = np.ones((self.width * 2 + 1, self.height * 2 + 1),
                                dtype=np.int8)
            self.pattern = []
        if (2 * self.exit[1] + 1, 2 * self.exit[0] + 1) in self.pattern:
            print("'42' pattern omitted beacuse the exit \
                  coordinates interferred")
            self.maze = np.ones((self.width * 2 + 1, self.height * 2 + 1),
                                dtype=np.int8)
            self.pattern = []
        x, y = (0, 0)
        self.maze[2 * x + 1, 2 * y + 1] = 0
        self.stages.append(self.maze.copy())
        stack = [(x, y)]
        rng = random.Random(self.seed)
        while len(stack) > 0:
            x, y = stack[-1]
            directions = [(0, 1), (1, 0), (-1, 0), (0, -1)]
            rng.shuffle(directions)
            for dx, dy in directions:
                nx, ny = x + dx, y + dy
                if nx >= 0 and (2 * nx + 1) < (self.width) * 2 \
                    and ny >= 0 and (ny * 2 + 1) < (self.height * 2) \
                        and self.maze[2 * nx + 1, 2 * ny + 1] == 1:
                    self.maze[2 * x + 1 + dx, 2 * y + 1 + dy] = 0
                    self.stages.append(self.maze.copy())
                    self.maze[2 * nx + 1, 2 * ny + 1] = 0
                    self.stages.append(self.maze.copy())
                    stack.append((nx, ny))
                    break
            else:
                stack.pop()
        self.maze[2 * self.entry[1] + 1, 2 * self.entry[0] + 1] = 0
        self.stages.append(self.maze.copy())
        self.maze[2 * self.exit[1] + 1, 2 * self.exit[0] + 1] = 0
        self.stages.append(self.maze.copy())

        @retry(tries=10)
        def imperfect_maze() -> None:
            """Creates a maze with random number of solutions.

            Walls of the maze are randomly picked and removed when possible.
            When randomly chosen walls fail the constraints for their removal,
            for example in small mazes, method retries up to 10 times.
            If it fails 10 times, reports that imperfect maze creation failed.
            """

            def inspect_surounding(nx: int, ny: int, dx: int, dy: int) -> bool:
                """When creating an imperfect maze, checks if a randomly picked
                wall can be removed in a logical sense and maze boundaries.

                Keyword arguments:

                nx, ny: coordinates of wall to be inspected

                dx, dy: direction coordinates from a passage towards the wall
                """
                if self.maze[nx, ny] != 1:
                    return False
                if (nx + dx >= self.maze.shape[0]
                        or ny + dy >= self.maze.shape[1]):
                    return False
                if self.maze[nx + dx, ny + dy] != 0:
                    return False
                if (nx + dx, ny + dy) in self.pattern:
                    return False
                merged_blocks = 0
                for i in [-1, 0, 1]:
                    for j in [-1, 0, 1]:
                        if self.maze[nx + i, ny + j] == 0:
                            merged_blocks += 1
                if merged_blocks >= 6:
                    return False
                return True

            points = rng.sample(self.path_positions, rng.randint(5, 10))
            for x, y in points:
                directions = [(0, 1), (1, 0), (-1, 0), (0, -1)]
                rng.shuffle(directions)
                for dx, dy in directions:
                    nx, ny = x + dx, y + dy
                    if inspect_surounding(nx, ny, dx, dy) is True:
                        self.maze[nx, ny] = 0
                        self.stages.append(self.maze.copy())
                        break

            if np.array_equal(self.stages[-1], stage_perfect):
                print("Imperfect maze creation failed, retrying...")
                raise RuntimeWarning()

        if self.perfect is False:
            stage_perfect = self.stages[-1]
            self.solve_maze()
            try:
                imperfect_maze()
            except Exception:
                print("Failed to create an imperfect maze after 10 attempts.")
                return

    def output_to_file(self) -> None:
        """Writes a maze in the output file using one hexadecimal
        digit per cell, where each digit encodes which walls are closed:

        Bit     Direction
        0(LSB)  North
        1       East
        2       South
        3       West
        """
        with open(self.output_file, 'w') as f:
            for i in range(0, self.width):
                ik = i * 2 + 1
                for j in range(0, self.height):
                    jk = 2 * j + 1
                    cell = (self.maze[ik, jk - 1] << 3) + \
                        (self.maze[ik + 1, jk] << 2) + \
                        (self.maze[ik, jk + 1] << 1) + \
                        self.maze[ik - 1, jk]
                    f.write(hex(cell)[2:].upper())
                f.write('\n')
            f.write(f"\n{self.entry[0]},{self.entry[1]}")
            f.write(f"\n{self.exit[0]},{self.exit[1]}\n")
            f.write(self.path_directions)

    def render(self) -> None:
        """
        Visual representation of the maze using ASCII rendering.
        """
        color_set = self.color_set

        def render_step(maze: Any) -> None:
            """Renders one state from a series of states in maze creation.

            Keyword arguments:

            maze: state of a maze
            """
            for i in range(maze.shape[0]):
                for j in range(maze.shape[1]):
                    if maze[i, j] == 1:
                        print(self.colors.colorize(color_set['block'],
                              color_set['wall']), end='')
                    elif i == self.entry[1] * 2 + 1 and \
                            j == self.entry[0] * 2 + 1:
                        print(self.colors.colorize(color_set['start'],
                              color_set['entry']), end='')
                    elif (i, j) in self.pattern:
                        print(self.colors.colorize(color_set['empty'],
                              color_set['42']), end='')
                    elif i == self.exit[1] * 2 + 1 and \
                            j == self.exit[0] * 2 + 1:
                        print(self.colors.colorize(color_set['end'],
                              color_set['exit']), end='')
                    elif (i, j) in self.path_positions and \
                            self.show_path is True:
                        print(self.colors.colorize(color_set['path'],
                              color_set['pass']), end='')
                    else:
                        print(self.colors.colorize(color_set['empty'],
                              color_set['pass']), end='')
                print('')

        if self.animation is True:
            for maze_stage in self.stages:
                subprocess.run('clear')
                render_step(maze_stage)
                time.sleep(0.01)
        else:
            render_step(self.maze)
        self.user_prompt()

    def user_prompt(self) -> None:
        """
        Prompts options to a user.

        Possible commands:\n
        1 - Re-generate a new maze\n
        2 - Show/hide path from entry to exit\n
        3 - Change maze color set\n
        4 - Animation on/off\n
        q - Quit
        """
        print("\n=== A-Maze-Ing===")
        print("1 - Re-generate a new maze")
        print("2 - Show/hide path from entry to exit")
        print("3 - Change maze color set")
        print("4 - Animation on/off")
        print("q - Quit")
        print("Choice:", end=' ', flush=True)
        choice = sys.stdin.readline().strip('\n')
        if choice == '1':
            subprocess.run('clear')
            self.create_maze()
            self.solve_maze()
            self.output_to_file()
            self.render()
        elif choice == '2':
            subprocess.run('clear')
            self.show_or_hide_path()
            self.render()
        elif choice == '3':
            subprocess.run('clear')
            self.change_color_set()
            self.render()
        elif choice == '4':
            subprocess.run('clear')
            self.animation_on_off()
            self.render()
        elif choice == 'q':
            print("Goodbye! 👋")
            exit()
        else:
            subprocess.run('clear')
            self.animation = False
            self.render()

    def find_path_directions(self, path: list[tuple[int, int]]) -> None:
        """
        Find directions of every path position (N, S, E, W)) and
        store them in self.path_directions (str)

        Args:
            list of logical path co-ordinates

        """
        directions: dict[tuple[int, int], str] = {(1, 0): "E",
                                                  (-1, 0): "W",
                                                  (0, 1): "S",
                                                  (0, -1): "N"}
        self.path_directions = ""
        for i in range(1, len(path)):
            x1, y1 = path[i - 1]
            x2, y2 = path[i]

            dx, dy = x2 - x1, y2 - y1
            self.path_directions += directions[(dx, dy)]

    def convert_path_to_positions(self, path: list[tuple[int, int]]) -> None:
        """
        Convert logical (x, y) to NumPy maze (row, column) and store it in
        self.path_positions for rendering

        Args:
            list of logical path co-ordinates

        """
        self.path_positions.clear()
        for x, y in path:
            self.path_positions.add((2 * y + 1, 2 * x + 1))
        for i in range(1, len(path)):
            x1, y1 = path[i - 1]
            x2, y2 = path[i]

            row1, col1 = 2 * y1 + 1, 2 * x1 + 1
            row2, col2 = 2 * y2 + 1, 2 * x2 + 1

            self.path_positions.add(((row1 + row2) // 2,
                                     (col1 + col2) // 2))

    def solve_maze(self) -> None:
        """
        Solving the maze using Breadth-First Search (BFS).

        BFS guarantees the shortest path between the maze
        entry and exit.
        """
        queue = deque([self.entry])
        visited: set[tuple[int, int]] = {self.entry}
        shortest_path: list[tuple[int, int]] = []
        directions = [(0, 1), (1, 0), (-1, 0), (0, -1)]
        parent: dict[tuple[int, int], tuple[int, int]] = {}

        while queue:
            x, y = queue.popleft()
            if (x, y) == self.exit:
                break
            for dx, dy in directions:
                nx = x + dx
                ny = y + dy

                if ((nx, ny) not in visited
                    and 0 <= nx < self.height
                    and 0 <= ny < self.width
                    and self.maze[2 * y + 1 + dy,
                                  2 * x + 1 + dx] == 0):
                    visited.add((nx, ny))
                    parent[(nx, ny)] = (x, y)
                    queue.append((nx, ny))

        if self.exit not in parent:
            print("\nNo path exists between entry and exit")
            self.path_positions.clear()
            self.path_directions = ""
            return

        pos = self.exit
        while pos != self.entry:
            shortest_path.append(pos)
            pos = parent[pos]

        shortest_path.append(self.entry)
        shortest_path.reverse()

        self.convert_path_to_positions(shortest_path)
        self.find_path_directions(shortest_path)
