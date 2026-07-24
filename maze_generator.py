from validator import configuration
import numpy as np
from typing import Any
import random
import time

# 0 1 2 3 4 5 6 7 8 width = 4 highest nx is 3
# w c w c w c w c w
# 1 1 1 1 1 1 1 1 1
# 1 0 1 0 1 1 1 1 1
# 1 0 0 0 1 1 1 1 1
# 1 1 1 1 1 1 1 1 1
# 1 1 1 1 1 1 1 1 1
# 1 1 1 1 1 1 1 1 1

class Colors:
    def __init__(self):
        # Regular colors
        self.red = '\033[91m'
        self.green = '\033[92m'
        self.blue = '\033[94m'
        self.yellow = '\033[93m'
        self.magenta = '\033[95m'
        self.cyan = '\033[96m'
        self.white = '\033[97m'
        self.reset = '\033[0m'
    
    def colorize(self, text, color):
        """Add color to text and handle reset automatically"""
        color_code = getattr(self, color.lower(), '')
        return f"{color_code}{text}{self.reset}"


class MazeGenerator:
    config = configuration('config.txt')
    if not config:
        exit()
    def __init__(self):
        self.height = self.config['width']
        self.width = self.config['height']
        self.entry = self.config['entry']
        self.exit = self.config['exit']
        self.output_file = self.config['output_file']
        self.maze = np.ones((self.width * 2 + 1, self.height * 2 + 1), dtype=np.int8)
        self.animation = False
        self.pattern = []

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


    def create_maze(self) -> None:
        self.create_42_pattern()
        if not self.pattern:
            print("Maze size doesn't allow '42' pattern in the middle.")
        if (2 * self.entry[0] + 1, 2 * self.entry[1] + 1) in self.pattern:
            print("'42' pattern omitted beacuse the entry coordinates interfered")
            self.maze = np.ones((self.width * 2 + 1, self.height * 2 + 1), dtype=np.int8)
            self.pattern = []
        if (2 * self.exit[0] + 1, 2 * self.exit[1] + 1) in self.pattern:
            print("'42' pattern omitted beacuse the exit coordinates interfered")
            self.maze = np.ones((self.width * 2 + 1, self.height * 2 + 1), dtype=np.int8)
            self.pattern = []
        x, y = (0, 0)
        self.maze[2 * x + 1, 2 * y + 1] = 0
        stack = [(x, y)]
        while len(stack) > 0:
            x, y = stack[-1] # x and y refer to cell-only coordinate system, as well as nx, ny
            directions = [(0, 1), (1, 0), (-1, 0), (0, -1)]
            random.shuffle(directions)
            for dx, dy in directions:
                nx, ny = x + dx, y + dy
                # print(f"nx={nx} ny={ny} width={self.width} height={self.height} maze[{2 * nx + 1, 2 * ny + 1}]")
                if nx >= 0 and (2 * nx + 1) < (self.width) * 2 and ny >= 0 and (ny * 2 + 1) < (self.height * 2) \
                    and self.maze[2 * nx + 1, 2 * ny + 1] == 1:
                        self.maze[2 * nx + 1, 2 * ny + 1] = 0 # nx, ny = 1, 0 maze[3, 1]
                        self.maze[2 * x + 1 + dx, 2 * y + 1 + dy] = 0 # x, y = 0, 0 maze[2, 1]
                        stack.append((nx, ny))
                        break
            else:
                stack.pop()
        self.maze[2 * self.entry[1] + 1, 2 * self.entry[0] + 1] = 0
        self.maze[2 * self.exit[1] + 1, 2 * self.exit[0] + 1] = 0
        # print(self.maze)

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
                    cell_WSEN = str(self.maze[ik, jk - 1]) + str(self.maze[ik + 1, jk]) + \
                        str(self.maze[ik, jk + 1]) + str(self.maze[ik - 1, jk])
                    cell = HEXA_MAP[cell_WSEN]
                    f.write(cell)
                f.write('\n')
            f.write(f"\n{self.entry[0]},{self.entry[1]}")
            f.write(f"\n{self.exit[0]},{self.exit[1]}")

    def render(self) -> None:
        colors = Colors()
        for i in range(self.maze.shape[0]):
            for j in range(self.maze.shape[1]):
                if self.maze[i, j] == 1:
                    print(colors.colorize('██', 'white'), end='', flush=True)
                    if self.animation:
                        time.sleep(0.01)
                elif i == self.entry[1] * 2 + 1 and j == self.entry[0] * 2 + 1:
                    print(colors.colorize('██', 'green'), end='') #alternative '🬋🭬'
                elif i == self.exit[1] * 2 + 1 and j == self.exit[0] * 2 + 1:
                    print(colors.colorize('██', 'red'), end='')  #alternative '🭮🬋'
                elif (i, j) in self.pattern:
                    print(colors.colorize('██', 'magenta'), end='', flush=True)
                    if self.animation:
                        time.sleep(0.01)
                else:
                    print('  ', end='', flush=True)
                    if self.animation:
                        time.sleep(0.01)
            print('')


if __name__ == "__main__":
    maze = MazeGenerator()
    maze.create_maze()
    maze.output_to_file()
    # maze.animation_on_off()
    # maze.solve();
    maze.render()
