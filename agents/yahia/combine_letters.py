# name: Combine letter files
# description: Merges A.txt ... Z.txt into AllLetters.txt, each content on a new line.
# order: 2
"""Yahia task 2: combine A.txt ... Z.txt into AllLetters.txt, each content on a new line."""
import re
import sys
import time
from pathlib import Path

OUT = "AllLetters.txt"


def get_folder():
    arg = sys.argv[1].strip().strip('"') if len(sys.argv) > 1 else ""
    return Path(arg or ".").resolve()


def main():
    folder = get_folder()
    files = sorted(p for p in folder.glob("*.txt") if re.fullmatch(r"[A-Za-z]\.txt", p.name))
    if not files:
        print(f"No single-letter .txt files (A.txt ... Z.txt) found in {folder}")
        return 1
    start = time.perf_counter()
    lines = [f.read_text(encoding="utf-8").strip() for f in files]
    (folder / OUT).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Combined {len(files)} files into {OUT}")
    print(f"Time: {time.perf_counter() - start:.2f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
