from validator import configuration
import numpy as np
from typing import Any
import random


# 0 1 2 3 4 5 6 7 8 width = 4 highest nx is 3
# w c w c w c w c w
# 1 1 1 1 1 1 1 1 1
# 1 0 1 0 1 1 1 1 1
# 1 0 0 0 1 1 1 1 1
# 1 1 1 1 1 1 1 1 1
# 1 1 1 1 1 1 1 1 1
# 1 1 1 1 1 1 1 1 1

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

    def create_maze(self) -> None:
        x, y = (0, 0)
        self.maze[2 * x + 1, 2 * y + 1] = 0
        self.maze[2 * self.entry[0] + 1, 2 * self.entry[1] + 1] = 0
        self.maze[2 * self.exit[0] + 1, 2 * self.exit[1] + 1] = 0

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


if __name__ == "__main__":
    maze = MazeGenerator()
    maze.create_maze()
    maze.output_to_file()
