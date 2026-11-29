# name: Baraa
# description: Creates 26 Excel files Doody_1.xlsx ... Doody_26.xlsx; column A holds 1-26 and column B holds A-Z, both shifted by one more position in each file.
# order: 6
"""Baraa task: 26 Excel files whose two columns rotate by one step per file.

Doody_1.xlsx  A: 1,2,...,26     B: A,B,...,Z
Doody_2.xlsx  A: 2,3,...,26,1   B: B,C,...,Z,A
...
Doody_26.xlsx A: 26,1,...,25    B: Z,A,...,Y
"""
import string
import sys
import time
from pathlib import Path

from openpyxl import Workbook

COUNT = 26
LETTERS = string.ascii_uppercase


def get_folder():
    arg = sys.argv[1].strip().strip('"') if len(sys.argv) > 1 else ""
    return Path(arg or ".").resolve()


def main():
    folder = get_folder()
    folder.mkdir(parents=True, exist_ok=True)
    start = time.perf_counter()
    for n in range(1, COUNT + 1):
        wb = Workbook()
        ws = wb.active
        ws.title = "Doody"
        for row in range(COUNT):
            ws.cell(row=row + 1, column=1, value=(n - 1 + row) % COUNT + 1)
            ws.cell(row=row + 1, column=2, value=LETTERS[(n - 1 + row) % COUNT])
        wb.save(folder / f"Doody_{n}.xlsx")
    print(f"Created {COUNT} files (Doody_1.xlsx ... Doody_{COUNT}.xlsx) in {folder}")
    print(f"Time: {time.perf_counter() - start:.2f}s")


if __name__ == "__main__":
    main()
