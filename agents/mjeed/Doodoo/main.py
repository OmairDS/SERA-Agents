# name: Doodoo (folder task demo)
# description: Example of a task that lives in its own folder with helper files. Prints a greeting and the file count; changes nothing.
# order: 5
"""Entry point of the Doodoo task. Helper files in this folder can be imported normally."""
import sys
from pathlib import Path

from helper import greet, count_files  # helper.py sits next to main.py


def main():
    arg = sys.argv[1].strip().strip('"') if len(sys.argv) > 1 else ""
    folder = Path(arg or ".").resolve()
    print(greet("Doodoo"))
    print(f"Working folder: {folder}")
    print(f"Files in it   : {count_files(folder)}")


if __name__ == "__main__":
    main()
