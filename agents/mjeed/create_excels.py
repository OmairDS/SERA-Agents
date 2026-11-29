# name: Create 50 Excel files
# description: Creates Excel_01.xlsx ... Excel_50.xlsx, each holding the numbers 1-100.
# order: 1
"""Mjeed task 1: create 50 Excel files, each holding the numbers 1-100 in column A."""
import sys
import time
from pathlib import Path

from openpyxl import Workbook

COUNT = 50


def get_folder():
    arg = sys.argv[1].strip().strip('"') if len(sys.argv) > 1 else ""
    return Path(arg or ".").resolve()


def main():
    folder = get_folder()
    folder.mkdir(parents=True, exist_ok=True)
    start = time.perf_counter()
    for i in range(1, COUNT + 1):
        wb = Workbook()
        ws = wb.active
        ws.title = "Numbers"
        for n in range(1, 101):
            ws.cell(row=n, column=1, value=n)
        wb.save(folder / f"Excel_{i:02d}.xlsx")
    print(f"Created {COUNT} files (Excel_01.xlsx ... Excel_{COUNT}.xlsx) in {folder}")
    print(f"Time: {time.perf_counter() - start:.2f}s")


if __name__ == "__main__":
    main()
