from mazegen import configuration, MazeGenerator
import sys


def a_maze_ing() -> None:
    try:
        if len(sys.argv) != 2:
            raise Exception("Provide a valid configuration file."
                            "\nUsage example: "
                            "python3 a_maze_ing.py config.txt")
        config = configuration(sys.argv[1])
        if not config:
            raise ValueError("Unable to create configuration"
                             " from the provided file.")
        maze = MazeGenerator(config)
        maze.create_maze()
        maze.solve_maze()
        maze.output_to_file()
        maze.render()
    except Exception as e:
        print(e)


if __name__ == "__main__":
    a_maze_ing()
