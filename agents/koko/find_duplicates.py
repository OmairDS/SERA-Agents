# name: Find duplicate files
# description: Finds files with identical content and writes DuplicatesReport.txt. Report only, nothing is deleted.
# order: 2
"""Koko task 2: find duplicate files (same content) in the folder. Report only - nothing is deleted."""
import hashlib
import sys
import time
from collections import defaultdict
from pathlib import Path

OUT = "DuplicatesReport.txt"


def get_folder():
    arg = sys.argv[1].strip().strip('"') if len(sys.argv) > 1 else ""
    return Path(arg or ".").resolve()


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    folder = get_folder()
    start = time.perf_counter()
    files = [p for p in folder.iterdir() if p.is_file() and p.name != OUT]
    by_size = defaultdict(list)
    for p in files:
        by_size[p.stat().st_size].append(p)
    groups = defaultdict(list)
    for same_size in by_size.values():
        if len(same_size) > 1:  # only hash files that could be duplicates
            for p in same_size:
                groups[sha256(p)].append(p.name)
    dupes = [sorted(names) for names in groups.values() if len(names) > 1]

    lines = [f"Duplicate report for {folder}", f"Files scanned: {len(files)}", ""]
    if dupes:
        for i, names in enumerate(dupes, 1):
            lines.append(f"Group {i}: " + ", ".join(names))
    else:
        lines.append("No duplicates found.")
    (folder / OUT).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Scanned {len(files)} files, {len(dupes)} duplicate group(s) -> {OUT}")
    print(f"Time: {time.perf_counter() - start:.2f}s")


if __name__ == "__main__":
    main()
