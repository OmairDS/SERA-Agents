<p align="center">
  <img src="assets/SERALogo.png" alt="SERA - Saudi Electricity Regulatory Authority" width="380">
</p>

# SERA Agents

> Made by **Abdullah Omair**, for test-case purposes. Collaborator: **Eng. Faisal Mutairi**.

Type `SERA` in PowerShell, pick an agent, pick a task. Every task is a Python script and runs on the folder you are currently in.

## Agents and tasks

_This table is generated automatically from the header lines of each task._

<!-- TASKS:START -->
| Agent | Task | What it does |
|---|---|---|
| **Koko** | Folder inventory | Lists every file in the current folder (name, type, size, date) into FolderInventory.csv. |
| **Koko** | Find duplicate files | Finds files with identical content and writes DuplicatesReport.txt. Report only, nothing is deleted. |
| **Mjeed** | Create 50 Excel files | Creates Excel_01.xlsx ... Excel_50.xlsx, each holding the numbers 1-100. |
| **Mjeed** | Combine Excel files | Merges every .xlsx in the current folder into MasterWorkbook.xlsx, one tab per file. |
| **Mjeed** | Summarize Excel files | Writes ExcelSummary.xlsx with one row per .xlsx in the folder: sheets, rows, columns, and the sum, min and max of its numbers. |
| **Mjeed** | Doodoo (folder task demo) | Example of a task that lives in its own folder with helper files. Prints a greeting and the file count; changes nothing. |
| **Mjeed** | Baraa | Creates 26 Excel files Doody_1.xlsx ... Doody_26.xlsx; column A holds 1-26 and column B holds A-Z, both shifted by one more position in each file. |
| **Yahia** | Create 26 letter files | Creates A.txt ... Z.txt, each containing its own letter. |
| **Yahia** | Combine letter files | Merges A.txt ... Z.txt into AllLetters.txt, each content on a new line. |
<!-- TASKS:END -->

## Requirements

- Windows with PowerShell
- [Python 3](https://www.python.org/downloads/) (tick **Add Python to PATH** during install)

## Install

```powershell
git clone https://github.com/OmairDS/DadaAgents.git
cd DadaAgents
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\Setup.ps1
```

`Setup.ps1` copies the files to `C:\SERA_Agents`, installs `openpyxl`, and adds the `SERA` command to your PowerShell profile. Close and reopen PowerShell afterwards. You can delete the cloned folder once setup finishes.

## Use

```powershell
cd C:\path\to\any\folder
SERA
```

Press a number to choose an agent, then a number to run a task. Press Enter to go back or exit.

## Example session

```
PS C:\Users\you\MyFolder> SERA

=== AGENTS ===
Working folder: C:\Users\you\MyFolder
1) Mjeed    - Excel specialist
2) Yahia    - Text-file specialist
3) Koko     - Folder housekeeping

Select an agent # (or press Enter to exit): 1

=== MJEED - TASKS ===
1) Create 50 Excel files
     Creates Excel_01.xlsx ... Excel_50.xlsx, each holding the numbers 1-100.
2) Combine Excel files
     Merges every .xlsx in the current folder into MasterWorkbook.xlsx, one tab per file.

Select a task # (or press Enter to go back): 1

Running Create 50 Excel files...
Created 50 files (Excel_01.xlsx ... Excel_50.xlsx) in C:\Users\you\MyFolder
Create 50 Excel files done in 0.60s.
```

## Add your own task

Drop a `.py` file into `agents\<agent-name>\` (for example `agents\mjeed\my_task.py`). That is all. Nothing else to edit, and it shows up in the menu next time you run `DadaAgents`.

Start the file with these header lines so the menu can show it properly:

```python
# name: My task
# description: What it does in one line.
# order: 4
```

- `order` is optional and sets the position in the menu (lower first).
- Without a header the menu still lists it, using the file name.
- The script receives the working folder as its first argument:

```python
arg = sys.argv[1].strip().strip('"') if len(sys.argv) > 1 else ""
folder = Path(arg or ".").resolve()
```

**A task with helper files** lives in its own folder, with `main.py` as the entry point:

```
agents\mjeed\Doodoo\main.py      <- the task (with the header lines)
agents\mjeed\Doodoo\helper.py    <- anything else it needs (imports, templates, data)
```

The menu lists `Doodoo` like any other task. `main.py` can `import helper` directly. See `agents\mjeed\Doodoo` for a working example. Folders starting with `_` or `.` are ignored.

**A new agent** is just a new folder under `agents\`, with an optional `about.txt` whose first line is shown next to its name.

**For everyone else:** upload the new `.py` to the matching folder on GitHub. People get it when they re-run the one-line installer.

## Update

It updates itself. Each time you open `SERA` it quietly checks GitHub (at most every 10 minutes). New agents and tasks are added, changed ones are replaced, and ones removed from the repo are removed locally. Files you created yourself are never touched. Offline? It just carries on.

To switch auto-update off, create an empty file named `.noupdate` in `C:\SERA_Agents`. To update on demand, re-run the one-line installer.

On GitHub, `update_readme.py` and the workflow in `.github\workflows` keep the task table in this README in sync automatically.

## Files

```
Setup.ps1      one-time installer
Agents.ps1     the menu
agents\        one folder per agent, one .py file per task
```

## Credits

- Made by **Abdullah Omair**
- Collaborator: **Eng. Faisal Mutairi**
- Built for test-case purposes
