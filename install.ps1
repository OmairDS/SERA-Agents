# One-command installer: downloads the project into C:\SERA_Agents and sets up the 'SERA' command.
$repo = "https://github.com/OmairDS/DadaAgents"   # <- put your GitHub repo URL here
$dest = "C:\SERA_Agents"

Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force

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

# --- Python check (before downloading anything) ---
if (-not (Find-Python)) {
    Write-Host "Python 3 was not found on this computer." -ForegroundColor Yellow
    if (Get-Command winget -ErrorAction SilentlyContinue) {
        $ans = Read-Host "Install Python now with winget? (Y/N)"
        if ($ans -match "^[Yy]") {
            winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements
            # refresh PATH for this window
            $env:Path = [Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [Environment]::GetEnvironmentVariable("Path","User")
        }
    }
    if (-not (Find-Python)) {
        Write-Host "Please install Python 3 from https://www.python.org/downloads/ (tick 'Add Python to PATH'), then run this command again." -ForegroundColor Red
        return
    }
}
Write-Host "Python found." -ForegroundColor Green

# --- Download the latest version to a temp folder, then copy it over C:\SERA_Agents ---
$tmp = Join-Path $env:TEMP "DadaAgents-src"
if (Test-Path $tmp) { Remove-Item $tmp -Recurse -Force }
$src = $null

if (Get-Command git -ErrorAction SilentlyContinue) {
    git clone --depth 1 "$repo.git" $tmp 2>&1 | Out-Null
    if ($LASTEXITCODE -eq 0 -and (Test-Path "$tmp\Setup.ps1")) {
        Remove-Item "$tmp\.git" -Recurse -Force -ErrorAction SilentlyContinue
        $src = $tmp
    }
}
if (-not $src) {
    $zip = Join-Path $env:TEMP "DadaAgents.zip"
    $ex  = Join-Path $env:TEMP "DadaAgents-extract"
    if (Test-Path $ex) { Remove-Item $ex -Recurse -Force }
    Invoke-WebRequest "$repo/archive/refs/heads/main.zip" -OutFile $zip
    Expand-Archive $zip -DestinationPath $ex -Force
    $src = (Get-ChildItem $ex -Directory | Select-Object -First 1).FullName
}
if (-not (Test-Path "$src\Setup.ps1")) {
    Write-Host "Download failed: could not get the project from $repo" -ForegroundColor Red
    return
}

New-Item -ItemType Directory -Force -Path $dest | Out-Null
Copy-Item (Join-Path $src "*") $dest -Recurse -Force
Write-Host "Latest version copied to $dest" -ForegroundColor Green

& "$dest\Setup.ps1"
