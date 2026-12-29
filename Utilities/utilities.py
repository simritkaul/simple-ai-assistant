import os

START_SEQUENCE = "\033[90m"  # ANSI escape code for gray text
END_SEQUENCE = "\033[0m"  # ANSI escape code to reset text colour


debug_enabled = os.getenv("DEBUG") == "True"


def log(text: str):
    if debug_enabled:
        print(f" {START_SEQUENCE}{text}{END_SEQUENCE}")
