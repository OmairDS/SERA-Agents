# name: Create 26 letter files
# description: Creates A.txt ... Z.txt, each containing its own letter.
# order: 1
"""Yahia task 1: create 26 text files (A.txt ... Z.txt), each containing its own letter."""
import string
import sys
import time
from pathlib import Path


def get_folder():
    arg = sys.argv[1].strip().strip('"') if len(sys.argv) > 1 else ""
    return Path(arg or ".").resolve()


def main():
    folder = get_folder()
    folder.mkdir(parents=True, exist_ok=True)
    start = time.perf_counter()
    for letter in string.ascii_uppercase:
        (folder / f"{letter}.txt").write_text(letter, encoding="utf-8")
    print(f"Created 26 files (A.txt ... Z.txt) in {folder}")
    print(f"Time: {time.perf_counter() - start:.2f}s")


if __name__ == "__main__":
    main()
