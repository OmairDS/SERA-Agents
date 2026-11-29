# name: Summarize Excel files
# description: Writes ExcelSummary.xlsx with one row per .xlsx in the folder: sheets, rows, columns, and the sum, min and max of its numbers.
# order: 3
"""Mjeed task 3: summarize every .xlsx in the folder into ExcelSummary.xlsx (one row per file)."""
import sys
import time
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font

OUT = "ExcelSummary.xlsx"
SKIP = {OUT.lower(), "masterworkbook.xlsx"}


def get_folder():
    arg = sys.argv[1].strip().strip('"') if len(sys.argv) > 1 else ""
    return Path(arg or ".").resolve()


def main():
    folder = get_folder()
    files = sorted(
        p for p in folder.glob("*.xlsx")
        if p.name.lower() not in SKIP and not p.name.startswith("~$")
    )
    if not files:
        print(f"No .xlsx files found in {folder}")
        return 1

    start = time.perf_counter()
    out = Workbook()
    ws = out.active
    ws.title = "Summary"
    ws.append(["File", "Sheets", "Rows", "Columns", "Numeric cells", "Sum", "Min", "Max"])
    for c in ws[1]:
        c.font = Font(bold=True)

    done = 0
    for f in files:
        try:
            wb = load_workbook(f, read_only=True, data_only=True)
        except Exception as e:
            print(f"  [SKIP] {f.name}: {e}")
            continue
        rows = cols = count = 0
        total, lo, hi = 0.0, None, None
        for sheet in wb.worksheets:
            rows += sheet.max_row or 0
            cols = max(cols, sheet.max_column or 0)
            for row in sheet.iter_rows(values_only=True):
                for v in row:
                    if isinstance(v, (int, float)) and not isinstance(v, bool):
                        count += 1
                        total += v
                        lo = v if lo is None else min(lo, v)
                        hi = v if hi is None else max(hi, v)
        ws.append([f.name, len(wb.worksheets), rows, cols, count, total, lo, hi])
        wb.close()
        done += 1

    ws.freeze_panes = "A2"
    for col, width in zip("ABCDEFGH", (28, 9, 9, 10, 15, 14, 12, 12)):
        ws.column_dimensions[col].width = width
    out.save(folder / OUT)
    print(f"Summarized {done} files into {OUT}")
    print(f"Time: {time.perf_counter() - start:.2f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
