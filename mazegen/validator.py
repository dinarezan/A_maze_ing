from pydantic import BaseModel, Field, model_validator, ValidationError
from typing import Any
from typing_extensions import Self


def read_config(file: str) -> dict[str, Any]:
    """Reads a configuration file line by line,
    spliting it into key:value pairs.
    Returns configuration as a dictionary ready for use
    or for optional pydatic validator.
    """
    config: dict[str, Any] = {}
    with open(file) as f:
        lines: list[str] = f.readlines()
    for line in lines:
        if line.startswith("#") or line.startswith("\n"):
            continue
        pair = line.split(sep='=')
        if len(pair) != 2:
            raise Exception("Provide a key value pair formated the "
                            "following way: KEY=value")
        config[pair[0].lower()] = pair[1].strip('\n')
    return config


class Validator(BaseModel):
    """Initializes a pydantic Validator object with arguments:\n
    width: int\n
    height: int\n
    entry: tuple[int, int]\n
    exit: tuple[int, int]\n
    output_file: str\n
    perfect: bool\n
    seed: int | None = None\n
    """
    width: int = Field(ge=1, le=200)
    height: int = Field(ge=1, le=200)
    entry: tuple[int, int]
    exit: tuple[int, int]
    output_file: str
    perfect: bool
    seed: int | None = None

    @model_validator(mode='before')
    @classmethod
    def create_tuple(cls, data: Any) -> Any:
        """
        @model_validator(mode='before')
        @classmethod

        Checks exit and entry values and turns them into a tuple.\n
        Raises a ValueError if coordinates do not consist of 2 inetegers.
        """
        check = ['entry', 'exit']
        for key in check:
            if key in data and isinstance(data[key], str):
                coor = data[key].split(',')
                if len(coor) != 2:
                    raise ValueError(f"{key.capitalize()} coordinates "
                                     "must consist of 2 integers")
                new = list(map(int, coor))
                data[key] = (new[0], new[1])
        return data

    @model_validator(mode='before')
    @classmethod
    def no_seed(cls, data: Any) -> Any:
        """
        @model_validator(mode='before')
        @classmethod

        If seed is not provided, sets it to None.
        If seed is provided, transforms it to integer, sending for further
        validation.
        """
        seed = data['seed']
        if seed != '':
            data['seed'] = int(seed)
        elif seed == '':
            data['seed'] = None
        else:
            return data
        return data

    @model_validator(mode='after')
    def empty_string(self) -> Self:
        """
        @model_validator(mode='after')

        Raises a ValueError if if a non .txt output_file is provided.\n
        If no output_file is provided, sets it to default maze.txt
        """
        if self.output_file == '':
            self.output_file = 'maze.txt'
        elif '.' not in self.output_file:
            self.output_file = self.output_file + '.txt'
        else:
            name = self.output_file.split('.')
            if len(name) != 2:
                raise ValueError("Invalid output file name")
            if name[1] != 'txt':
                raise ValueError("Only .txt format for output"
                                 " file is supported.")
        return self

    @model_validator(mode='after')
    def coordinates(self) -> Self:
        """
        @model_validator(mode='after)

        Raises a ValueError if entry and exit coordinates are equal or
        out of the bounds of the maze.
        """
        a, b = self.entry
        c, d = self.exit
        if a < 0 or b < 0:
            raise ValueError("Entry coordinates have to be positive.")
        if a >= self.width or b >= self.height:
            raise ValueError("Entry coordinates have to be within"
                             " the size of the maze")
        if c < 0 or d < 0:
            raise ValueError("Exit coordinates have to be positive.")
        if c >= self.width or d >= self.height:
            raise ValueError("Exit coordinates have to be within"
                             " the size of the maze")
        if self.entry == self.exit:
            raise ValueError("Entry and Exit coordinates should differ.")
        return self


def configuration(file: str) -> dict[str, Any] | None:
    """
    Reads from a file given as an argument and returns fully validated
    dictionary of maze parameters, ready to be initialized into
    the MazeGenerator.\n
    On error returns None. Function's return value should be checked before
    passing it to the MazeGenerator.
    """
    try:
        config = read_config(file)
        validator = Validator(**config)
        return validator.model_dump()
    except ValidationError as e:
        error_count = e.error_count()
        plural = "error" if error_count == 1 else "errors"
        print(f"{error_count} validation {plural} for Validator")
        for error in e.errors():
            field_name = " -> ".join(str(loc) for loc in error['loc'])
            raw_msg = str(error['msg'])
            if not field_name:
                print(raw_msg.removeprefix("Value error, "))
            else:
                print(f"{field_name}: {raw_msg}")
        return None
    except Exception as e:
        print(e)
        return None
