# name: Folder inventory
# description: Lists every file in the current folder (name, type, size, date) into FolderInventory.csv.
# order: 1
"""Koko task 1: list every file in the folder into FolderInventory.csv and show a summary by type."""
import csv
import sys
import time
from collections import Counter
from datetime import datetime
from pathlib import Path

OUT = "FolderInventory.csv"


def get_folder():
    arg = sys.argv[1].strip().strip('"') if len(sys.argv) > 1 else ""
    return Path(arg or ".").resolve()


def main():
    folder = get_folder()
    start = time.perf_counter()
    files = sorted(p for p in folder.iterdir() if p.is_file() and p.name != OUT)
    counts = Counter()
    with open(folder / OUT, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["Name", "Extension", "Size (KB)", "Modified"])
        for p in files:
            st = p.stat()
            ext = p.suffix.lower() or "(none)"
            counts[ext] += 1
            w.writerow([p.name, ext, round(st.st_size / 1024, 1),
                        datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M")])
    print(f"Listed {len(files)} files -> {OUT}")
    for ext, n in counts.most_common():
        print(f"  {ext:<10} {n}")
    print(f"Time: {time.perf_counter() - start:.2f}s")


if __name__ == "__main__":
    main()
