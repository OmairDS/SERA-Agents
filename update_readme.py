"""Rebuilds the tasks table in README.md from the header lines of every task under agents/.

Run it yourself:   python update_readme.py
Or let GitHub do it: .github/workflows/update-readme.yml runs it whenever agents/ changes.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
AGENTS = ROOT / "agents"
README = ROOT / "README.md"
START, END = "<!-- TASKS:START -->", "<!-- TASKS:END -->"


def header(lines, key):
    for line in lines:
        m = re.match(rf"^#\s*{key}:\s*(.+)$", line)
        if m:
            return m.group(1).strip()
    return None


def read_task(py, fallback):
    lines = py.read_text(encoding="utf-8", errors="ignore").splitlines()[:15]
    name = header(lines, "name") or re.sub(r"^\d+_", "", fallback).replace("_", " ").title()
    desc = header(lines, "description") or "(no description)"
    order = header(lines, "order")
    return name, desc, int(order) if order and order.isdigit() else 99


def collect():
    rows = []
    for agent in sorted(p for p in AGENTS.iterdir() if p.is_dir()):
        tasks = []
        for py in agent.glob("*.py"):
            if not py.name.startswith("_"):
                tasks.append(read_task(py, py.stem))
        for sub in agent.iterdir():
            main = sub / "main.py"
            if sub.is_dir() and not sub.name.startswith(("_", ".")) and main.exists():
                tasks.append(read_task(main, sub.name))
        for name, desc, order in sorted(tasks, key=lambda t: (t[2], t[0])):
            rows.append((agent.name.title(), name, desc))
    return rows


def main():
    rows = collect()
    table = ["| Agent | Task | What it does |", "|---|---|---|"]
    table += [f"| **{a}** | {n} | {d} |" for a, n, d in rows]
    block = f"{START}\n" + "\n".join(table) + f"\n{END}"

    text = README.read_text(encoding="utf-8")
    if START in text and END in text:
        text = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _: block, text, flags=re.S)
    else:
        raise SystemExit(f"Add {START} and {END} to README.md where the table should go.")
    README.write_text(text, encoding="utf-8")
    print(f"README updated: {len(rows)} tasks.")


if __name__ == "__main__":
    main()
