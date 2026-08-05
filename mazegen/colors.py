class Colors:
    def __init__(self) -> None:
        """
        Initializing creates various colors attributes.
        """
        self.reset = '\033[0m'

        # Soft / Low-Intensity Text Colors (Muted Foreground)
        self.black = '\033[30m'
        self.red = '\033[31m'
        self.green = '\033[32m'
        self.yellow = '\033[33m'
        self.blue = '\033[34m'
        self.magenta = '\033[35m'
        self.cyan = '\033[36m'
        self.white = '\033[37m'
        self.dark_grey = '\033[90m'
        self.dark_sepia = '\033[38;5;94m'
        self.deep_purple = '\033[38;5;91m'

        # Soft Background Colors (Crucial for low-contrast solid blocks)
        self.bg_black = '\033[40m'
        self.bg_red = '\033[41m'
        self.bg_green = '\033[42m'
        self.bg_yellow = '\033[43m'
        self.bg_blue = '\033[44m'
        self.bg_magenta = '\033[45m'
        self.bg_cyan = '\033[46m'
        self.bg_white = '\033[47m'
        self.bg_sand = '\033[48;5;222m'
        self.bg_antique_paper = '\033[48;5;180m'
        self.bg_sky_blue = '\033[48;5;117m'
        self.bg_warm_ivory = '\033[48;5;228m'
        self.bg_dark_plum = '\033[48;5;53m'

        self._current_set_index = 0

        # 6 Low-Contrast, Muted Themes
        self.sets = [
            # Set 0: Fortress (Brick vs Dark Grey)
            {
                'wall': 'white',
                'pass': 'dark_grey',
                'entry': 'cyan',
                'exit': 'red',
                '42': 'bg_sand',
                'path': '🔹',
                'block': '🧱',
                'empty': '  ',
                'start': '🐢',
                'end': '🏁'
            },
            # Set 1: Nord / Arctic Ice (Soft Slate Blue & Frozen Blue)
            {
                'wall': 'bg_green',
                'pass': 'bg_black',
                'entry': 'bg_black',
                'exit': 'bg_black',
                '42': 'bg_blue',
                'path': '🔹',
                'block': '░░',
                'empty': '  ',
                'start': '🐇',
                'end': '🥕'
            },
            # Set 2: Desert Sand (Warm, low-contrast browns/yellows)
            {
                'wall': 'dark_sepia',
                'pass': 'dark_grey',
                'entry': 'bg_black',
                'exit': 'bg_black',
                '42': 'bg_yellow',
                'path': '🔸',
                'block': '▒▒',
                'empty': '  ',
                'start': '🔑',
                'end': '🔒'
            },
            # Set 3: Vintage Paper (Muted white walls, soft grey paths)
            {
                'wall': 'bg_antique_paper',
                'pass': 'dark_grey',
                'entry': 'bg_warm_ivory',
                'exit': 'bg_warm_ivory',
                '42': 'bg_sand',
                'path': '🔸',
                'block': '  ',
                'empty': '  ',
                'start': '🐹',
                'end': '🧀'
            },
            # Set 4: Twilight Lavender (Soft pink and deep purples)
            {
                'wall': 'bg_magenta',
                'pass': 'bg_dark_plum',
                'entry': 'bg_dark_plum',
                'exit': 'bg_dark_plum',
                '42': 'bg_white',
                'path': '💦',
                'block': '░░',
                'empty': '  ',
                'start': '🦩',
                'end': '🪷 '
            },
            # Set 5: Matrix Rain-washed (Ultra-low contrast dark greys)
            {
                'wall': 'dark_grey',
                'pass': 'bg_black',
                'entry': 'bg_white',
                'exit': 'bg_black',
                '42': 'bg_magenta',
                'path': '🔳',
                'block': '▒▒',
                'empty': '  ',
                'start': '💣',
                'end': '💥'
            },
            # Set 6: Sky Fall (Cloud walls, soft grey paths)
            {
                'wall': 'bg_sky_blue',
                'pass': 'dark_grey',
                'entry': 'dark_grey',
                'exit': 'dark_grey',
                '42': 'bg_sand',
                'path': '☁️ ',
                'block': '  ',
                'empty': '  ',
                'start': '🐥',
                'end': '🐛'
            }
        ]

    def colorize(self, text: str, color_name: str) -> str:
        """Adds color to text or sets it to default when the color is not
        found within the class attributes.\n
        Keyword arguments:\n
        text: text to be colored\n
        color_name: name of the color
        """
        color_code = getattr(self, color_name.lower(), '')
        return f"{color_code}{text}{self.reset}"

    def change_color_set(self) -> dict[str, str]:
        """
        Rotates through 6 color sets. Returns next color set every time
        when called.
        """
        current_set = self.sets[self._current_set_index % len(self.sets)]
        self._current_set_index += 1
        return current_set
