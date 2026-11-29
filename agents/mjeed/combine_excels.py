# name: Combine Excel files
# description: Merges every .xlsx in the current folder into MasterWorkbook.xlsx, one tab per file.
# order: 2
"""Mjeed task 2: combine every .xlsx in the folder into MasterWorkbook.xlsx (one tab per file)."""
import re
import sys
import time
from copy import copy
from pathlib import Path

from openpyxl import Workbook, load_workbook

MASTER = "MasterWorkbook.xlsx"


def get_folder():
    arg = sys.argv[1].strip().strip('"') if len(sys.argv) > 1 else ""
    return Path(arg or ".").resolve()


def safe_title(name, used):
    name = re.sub(r"[\\/*?:\[\]]", "_", name).strip("'")[:31] or "Sheet"
    base, i = name, 2
    while name.lower() in used:
        suffix = f"_{i}"
        name = base[: 31 - len(suffix)] + suffix
        i += 1
    used.add(name.lower())
    return name


def copy_sheet(src, dst):
    for row in src.iter_rows():
        for c in row:
            n = dst.cell(row=c.row, column=c.column, value=c.value)
            if c.has_style:
                n.font = copy(c.font)
                n.fill = copy(c.fill)
                n.border = copy(c.border)
                n.alignment = copy(c.alignment)
                n.number_format = c.number_format
    for key, dim in src.column_dimensions.items():
        dst.column_dimensions[key].width = dim.width
    for key, dim in src.row_dimensions.items():
        dst.row_dimensions[key].height = dim.height
    for rng in src.merged_cells.ranges:
        dst.merge_cells(str(rng))
    dst.freeze_panes = src.freeze_panes


def main():
    folder = get_folder()
    files = sorted(
        p for p in folder.glob("*.xlsx")
        if p.name.lower() != MASTER.lower() and not p.name.startswith("~$")
    )
    if not files:
        print(f"No .xlsx files found in {folder}")
        return 1

    start = time.perf_counter()
    master = Workbook()
    master.remove(master.active)
    used = set()
    done = 0
    print(f"Folder: {folder}\nFiles : {len(files)}")
    for f in files:
        try:
            wb = load_workbook(f, data_only=True)  # values, so formulas never break
        except Exception as e:
            print(f"  [SKIP] {f.name}: {e}")
            continue
        multi = len(wb.worksheets) > 1
        for ws in wb.worksheets:
            title = safe_title(f"{f.stem}_{ws.title}" if multi else f.stem, used)
            copy_sheet(ws, master.create_sheet(title))
        wb.close()
        done += 1
    if not master.worksheets:
        print("Nothing copied.")
        return 1
    master.save(folder / MASTER)
    print(f"Merged {done} files into {MASTER}")
    print(f"Time: {time.perf_counter() - start:.2f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
