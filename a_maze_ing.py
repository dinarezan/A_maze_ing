from validator import configuration
from colors import Colors
import numpy as np
from typing import Any
from numpy import ndarray
from collections import deque
import random
import time
import sys
import subprocess


class MazeGenerator:
    if len(sys.argv) != 2:
        print("Provide a valid configuration file.")
        print("Usage example: python3 a_maze_ing.py config.txt")
        exit()
    config = configuration(sys.argv[1])

    def __init__(self) -> None:
        if not self.config:
            raise ValueError("Unable to create configuration \
                              from the provided file.")
        self.height = self.config['width']
        self.width = self.config['height']
        self.entry = self.config['entry']
        self.exit = self.config['exit']
        self.output_file = self.config['output_file']
        self.maze = np.ones((self.width * 2 + 1, self.height * 2 + 1),
                            dtype=np.int8)
        self.new_pattern = False
        self.animation = False
        self.stages: list[ndarray[tuple[int, int], np.dtype[np.int8]]] = []
        self.pattern: list[tuple[int, int]] = []
        self.shortest_path: list[tuple[int, int]] = []
        self.colors = Colors()
        self.color_set = self.colors.change_color_set()

    def change_color_set(self) -> None:
        self.color_set = self.colors.change_color_set()

    def animation_on_off(self) -> None:
        if self.animation is False:
            self.animation = True
        else:
            self.animation = False

    def create_42_pattern(self) -> None:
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

    def create_maze(self) -> ndarray[tuple[int, int], np.dtype[np.int8]]:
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
        while len(stack) > 0:
            x, y = stack[-1]
            directions = [(0, 1), (1, 0), (-1, 0), (0, -1)]
            random.shuffle(directions)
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
        return self.maze

    def output_to_file(self) -> None:
        HEXA_MAP = {'0000': '0', '0001': '1', '0010': '2', '0011': '3',
                    '0100': '4', '0101': '5', '0110': '6', '0111': '7',
                    '1000': '8', '1001': '9', '1010': 'A', '1011': 'B',
                    '1100': 'C', '1101': 'D', '1110': 'E', '1111': 'F'}
        with open(self.output_file, 'w') as f:
            for i in range(0, self.width):
                ik = i * 2 + 1
                for j in range(0, self.height):
                    jk = 2 * j + 1
                    cell_WSEN = str(self.maze[ik, jk - 1]) + \
                        str(self.maze[ik + 1, jk]) + \
                        str(self.maze[ik, jk + 1]) + str(self.maze[ik - 1, jk])
                    cell = HEXA_MAP[cell_WSEN]
                    f.write(cell)
                f.write('\n')
            f.write(f"\n{self.entry[0]},{self.entry[1]}")
            f.write(f"\n{self.exit[0]},{self.exit[1]}")

    def render(self) -> None:
        color_set = self.color_set

        def render_step(maze: Any) -> None:
            for i in range(maze.shape[0]):
                for j in range(maze.shape[1]):
                    if maze[i, j] == 1:
                        print(self.colors.colorize(color_set['block'],
                              color_set['wall']), end='', flush=True)
                    elif i == self.entry[1] * 2 + 1 and \
                            j == self.entry[0] * 2 + 1:
                        print(self.colors.colorize(color_set['block'],
                              color_set['entry']), end='')
                    elif i == self.exit[1] * 2 + 1 and \
                            j == self.exit[0] * 2 + 1:
                        print(self.colors.colorize(color_set['empty'],
                              color_set['exit']), end='')
                    elif (i, j) in self.pattern:
                        print(self.colors.colorize(color_set['empty'],
                              color_set['42']), end='', flush=True)
                    else:
                        print(self.colors.colorize(color_set['empty'],
                              color_set['pass']), end='', flush=True)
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
            self.output_to_file()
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
            exit()
        else:
            subprocess.run('clear')
            self.animation = False
            self.render()

    def solve_maze(self) -> None:
        """
        Solve the maze using Breadth-First Search (BFS).

        BFS guarantees the shortest path between the maze
        entry and exit.
        """
        start = self.entry
        end = self.exit
        queue = deque([start])
        visited: set[tuple[int, int]] = set()
        



def a_maze_ing() -> None:
    try:
        maze = MazeGenerator()
        maze.create_maze()
        maze.output_to_file()
        #maze.solve_maze()
        maze.render()
    except Exception as e:
        print(e)


if __name__ == "__main__":
    a_maze_ing()
