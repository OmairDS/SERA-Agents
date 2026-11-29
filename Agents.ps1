# SERA - pick an agent, pick a task. It runs on the folder you are currently in.
# Agents = sub-folders of .\agents ; tasks = the .py files inside them. Nothing else to register.
$root      = $PSScriptRoot
$agentsDir = Join-Path $root "agents"
$target    = (Get-Location).Path

function Find-Python {
    foreach ($c in "python", "py") {
        if (Get-Command $c -ErrorAction SilentlyContinue) {
            try {
                $v = & $c --version 2>&1
                if ($LASTEXITCODE -eq 0 -and "$v" -match "Python 3") { return $c }
            } catch {}
        }
    }
    return $null
}
# Auto-update from GitHub first (silent when nothing is new or you are offline)
$updater = Join-Path $root "Update.ps1"
if (Test-Path $updater) {
    $selfChanged = & $updater
    if (@($selfChanged) -contains $true) { & (Join-Path $root "Agents.ps1"); return }   # restart on the new menu
}

$python = Find-Python
if (-not $python) { Write-Host "Python was not found. Install Python and tick 'Add to PATH'." -ForegroundColor Red; return }

function Get-Header($lines, $key) {
    foreach ($l in $lines) {
        if ($l -match ("^#\s*" + $key + ":\s*(.+)$")) { return $Matches[1].Trim() }
    }
    return $null
}

function Get-Agents {
    $result = @()
    $textInfo = (Get-Culture).TextInfo
    foreach ($dir in (Get-ChildItem $agentsDir -Directory | Sort-Object Name)) {
        $about = Join-Path $dir.FullName "about.txt"
        $desc  = ""
        if (Test-Path $about) { $desc = ((Get-Content $about -TotalCount 1 -Encoding UTF8) | Out-String).Trim() }
        $tasks = @()
        # A task is either  agents\<agent>\task.py   or a folder  agents\<agent>\<task>\main.py  (+ helper files)
        $entries = @()
        foreach ($f in (Get-ChildItem $dir.FullName -Filter *.py -File | Where-Object { $_.Name -notlike "_*" })) {
            $entries += [pscustomobject]@{ file = $f; fallback = $f.BaseName }
        }
        foreach ($sub in (Get-ChildItem $dir.FullName -Directory | Where-Object { $_.Name -notlike "_*" -and $_.Name -notlike ".*" })) {
            $main = Join-Path $sub.FullName "main.py"
            if (Test-Path $main) { $entries += [pscustomobject]@{ file = (Get-Item $main); fallback = $sub.Name } }
        }
        foreach ($e in $entries) {
            $f = $e.file
            $head = @(Get-Content $f.FullName -TotalCount 15 -Encoding UTF8)
            $name = Get-Header $head "name"
            if (-not $name) { $name = $textInfo.ToTitleCase(($e.fallback -replace '^\d+_', '' -replace '_', ' ')) }
            $d = Get-Header $head "description"
            if (-not $d) { $d = "(no description)" }
            $order = 99
            $o = Get-Header $head "order"
            if ($o) { [int]::TryParse($o, [ref]$order) | Out-Null }
            $tasks += [pscustomobject]@{ name = $name; description = $d; script = $f.FullName; order = $order }
        }
        if ($tasks.Count -gt 0) {
            $tasks = @($tasks | Sort-Object order, name)
            $result += [pscustomobject]@{
                name = $textInfo.ToTitleCase($dir.Name); description = $desc; tasks = $tasks
            }
        }
    }
    return $result
}

function Read-Choice($prompt, $max) {
    while ($true) {
        $answer = Read-Host $prompt
        if ([string]::IsNullOrWhiteSpace($answer)) { return $null }
        $n = 0
        if ([int]::TryParse($answer, [ref]$n) -and $n -ge 1 -and $n -le $max) { return $n }
        Write-Host "Please enter a number from 1 to $max." -ForegroundColor Yellow
    }
}

while ($true) {
    $agents = @(Get-Agents)   # re-scanned every time, so new tasks appear immediately
    if ($agents.Count -eq 0) { Write-Host "No agents found in $agentsDir" -ForegroundColor Red; break }

    Write-Host ""
    Write-Host "=== AGENTS ===" -ForegroundColor Cyan
    Write-Host "Working folder: $target" -ForegroundColor DarkGray
    for ($i = 0; $i -lt $agents.Count; $i++) {
        Write-Host ("{0}) {1,-8} - {2}" -f ($i + 1), $agents[$i].name, $agents[$i].description)
    }
    $a = Read-Choice "`nSelect an agent # (or press Enter to exit)" $agents.Count
    if ($null -eq $a) { break }
    $agent = $agents[$a - 1]
    $tasks = @($agent.tasks)

    while ($true) {
        Write-Host ""
        Write-Host "=== $($agent.name.ToUpper()) - TASKS ===" -ForegroundColor Cyan
        for ($j = 0; $j -lt $tasks.Count; $j++) {
            Write-Host ("{0}) {1}" -f ($j + 1), $tasks[$j].name) -ForegroundColor Yellow
            Write-Host ("     {0}" -f $tasks[$j].description) -ForegroundColor Gray
        }
        $t = Read-Choice "`nSelect a task # (or press Enter to go back)" $tasks.Count
        if ($null -eq $t) { break }
        $task = $tasks[$t - 1]
        Write-Host "`nRunning $($task.name)..." -ForegroundColor Cyan
        $sw = [Diagnostics.Stopwatch]::StartNew()
        & $python $task.script $target
        if ($LASTEXITCODE -eq 0) {
            Write-Host ("{0} done in {1:N2}s." -f $task.name, $sw.Elapsed.TotalSeconds) -ForegroundColor Green
        } else {
            Write-Host "$($task.name) failed (exit code $LASTEXITCODE)." -ForegroundColor Red
        }
    }
}
