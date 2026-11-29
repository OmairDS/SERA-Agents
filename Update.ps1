# Update.ps1 - quiet auto-update from GitHub. Called by Agents.ps1 each time you open the menu.
# Adds new/changed agents and tasks, removes ones deleted from the repo, keeps your own local-only files.
# Returns $true when Agents.ps1 itself was replaced (so the menu can restart on the new version).
# Turn it off: create an empty file named  .noupdate  in this folder.
$repo = "OmairDS/DadaAgents"
$root = $PSScriptRoot
$verFile      = Join-Path $root ".version"
$manifestFile = Join-Path $root ".manifest"
$stamp        = Join-Path $root ".lastcheck"

if (Test-Path (Join-Path $root ".noupdate")) { return $false }
# check at most every 10 minutes (keeps startup fast and avoids GitHub rate limits)
if ((Test-Path $stamp) -and (((Get-Date) - (Get-Item $stamp).LastWriteTime).TotalMinutes -lt 10)) { return $false }

try {
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    $sha = (Invoke-RestMethod -Uri "https://api.github.com/repos/$repo/commits/main" `
            -Headers @{ Accept = "application/vnd.github.sha"; "User-Agent" = "DadaAgents" } -TimeoutSec 4).ToString().Trim()
} catch { return $false }          # offline or rate-limited: just carry on silently

Set-Content -Path $stamp -Value (Get-Date).ToString("o")
$old = ""
if (Test-Path $verFile) { $old = (Get-Content $verFile -Raw).Trim() }
if ($sha -eq $old) { return $false }

# --- something new on GitHub: download it ---
$zip = Join-Path $env:TEMP "DadaAgents-update.zip"
$ex  = Join-Path $env:TEMP "DadaAgents-update"
try {
    Invoke-WebRequest "https://github.com/$repo/archive/$sha.zip" -OutFile $zip -TimeoutSec 60 -UseBasicParsing
    if (Test-Path $ex) { Remove-Item $ex -Recurse -Force }
    Expand-Archive $zip -DestinationPath $ex -Force
    $src = (Get-ChildItem $ex -Directory | Select-Object -First 1).FullName
} catch { return $false }
if (-not $src -or -not (Test-Path (Join-Path $src "Agents.ps1"))) { return $false }

# relative paths of everything in the repo (the .github folder is not needed locally)
$newFiles = @()
foreach ($f in (Get-ChildItem $src -Recurse -File)) {
    $rel = $f.FullName.Substring($src.Length + 1)
    if ($rel -like ".github*" -or $rel -like ".git\*" -or $rel -eq ".gitignore") { continue }
    $newFiles += $rel
}

# copy new/changed files; the two scripts that are running go last
$self   = @("Agents.ps1", "Update.ps1")
$ordered = @($newFiles | Where-Object { $self -notcontains $_ }) + @($newFiles | Where-Object { $self -contains $_ })
$added = 0; $changed = 0; $agentsChanged = $false
foreach ($rel in $ordered) {
    $from = Join-Path $src $rel
    $to   = Join-Path $root $rel
    if (Test-Path $to) {
        if ((Get-FileHash $from).Hash -eq (Get-FileHash $to).Hash) { continue }
        $changed++
        if ($rel -eq "Agents.ps1") { $agentsChanged = $true }
    } else { $added++ }
    New-Item -ItemType Directory -Force -Path (Split-Path $to) | Out-Null
    Copy-Item $from $to -Force
}

# remove files that earlier updates installed but the repo no longer has (your own local files are never touched)
$removed = 0
if (Test-Path $manifestFile) {
    foreach ($rel in (Get-Content $manifestFile)) {
        if ($rel -and ($newFiles -notcontains $rel)) {
            $p = Join-Path $root $rel
            if (Test-Path $p) { Remove-Item $p -Force -ErrorAction SilentlyContinue; $removed++ }
        }
    }
    # drop folders left empty under agents\
    $agentsDir = Join-Path $root "agents"
    if (Test-Path $agentsDir) {
        Get-ChildItem $agentsDir -Directory -Recurse | Sort-Object { $_.FullName.Length } -Descending | ForEach-Object {
            if (-not (Get-ChildItem $_.FullName -Force)) { Remove-Item $_.FullName -Force -ErrorAction SilentlyContinue }
        }
    }
}

Set-Content -Path $manifestFile -Value $newFiles
Set-Content -Path $verFile -Value $sha
Write-Host ("SERA updated from GitHub: {0} new, {1} changed, {2} removed." -f $added, $changed, $removed) -ForegroundColor Green
return $agentsChanged
