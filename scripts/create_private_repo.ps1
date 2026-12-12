# Crée le dépôt privé GitHub et pousse la branche main
param(
    [string]$RepoName = "eliel-studio-s1"
)

$ErrorActionPreference = "Stop"
$Gh = "C:\Program Files\GitHub CLI\gh.exe"
if (-not (Test-Path $Gh)) {
    $Gh = (Get-Command gh -ErrorAction Stop).Source
}

$RepoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $RepoRoot

& $Gh auth status 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Connexion GitHub requise..."
    & $Gh auth login --git-protocol https --web
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

$HasOrigin = git remote | Select-String -Pattern "^origin$"
if (-not $HasOrigin) {
    & $Gh repo create $RepoName --private --source=. --remote=origin --push
} else {
    git push -u origin main
}
