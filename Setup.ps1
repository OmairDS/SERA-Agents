# One-time setup: installs to C:\SERA_Agents, installs openpyxl, adds the 'SERA' command to PowerShell.
$dest = "C:\SERA_Agents"
if ($PSScriptRoot -ne $dest) {
    New-Item -ItemType Directory -Force -Path $dest | Out-Null
    Copy-Item -Path (Join-Path $PSScriptRoot "*") -Destination $dest -Recurse -Force
    Write-Host "Copied files to $dest" -ForegroundColor Green
}
Get-ChildItem $dest -Recurse -File | Unblock-File
try { Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned -Force } catch {}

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
$python = Find-Python
if (-not $python) { Write-Host "Python not found. Install it from python.org (tick 'Add to PATH'), then run Setup again." -ForegroundColor Red; return }
& $python -m pip install openpyxl matplotlib --quiet
Write-Host "openpyxl and matplotlib ready." -ForegroundColor Green

$cmd    = "SERA"          # <- the command name you type in PowerShell (change here if you like)
$marker = "# SERA"
$oldMarkers = @("# AbdulAgents", "# Dada294", "# DadaAgents", "# SERA")
if (-not (Test-Path $PROFILE)) { New-Item -ItemType File -Force -Path $PROFILE | Out-Null }

# Remove any older block this installer added (marker line + the function line after it),
# so older command names (e.g. AbdulAgents, Dada294, DadaAgents) are replaced cleanly.
$lines = @(Get-Content $PROFILE)
$out = New-Object System.Collections.Generic.List[string]
for ($i = 0; $i -lt $lines.Count; $i++) {
    if ($oldMarkers -contains $lines[$i].Trim()) { $i++; continue }
    $out.Add($lines[$i])
}
Set-Content -Path $PROFILE -Value $out

Add-Content -Path $PROFILE -Value "`n$marker`nfunction $cmd { & `"$dest\Agents.ps1`" }"
Write-Host "Added the '$cmd' command to your PowerShell profile." -ForegroundColor Green
Write-Host "`nDone. Close and reopen PowerShell, go to any folder, and type: $cmd" -ForegroundColor Cyan
