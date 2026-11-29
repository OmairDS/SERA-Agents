"""Helper used by main.py. Add as many helper files as you need next to main.py."""
from pathlib import Path


def greet(name):
    return f"Hello from {name}, running with a helper file!"


def count_files(folder):
    return sum(1 for p in Path(folder).iterdir() if p.is_file())
