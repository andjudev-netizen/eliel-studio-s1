# Applique la configuration UE5 légère (Lumen/RT désactivés) au projet Third Person créé dans UE5_Project/
param(
    [string]$ProjectDir
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot

if (-not $ProjectDir) {
    $UProject = Get-ChildItem -Path (Join-Path $RepoRoot "UE5_Project") -Filter "*.uproject" -Recurse | Select-Object -First 1
    if (-not $UProject) {
        Write-Error "Aucun fichier .uproject trouvé dans UE5_Project/. Crée d'abord le projet Third Person dans UE5."
    }
    $ProjectDir = $UProject.DirectoryName
}

$ConfigDir = Join-Path $ProjectDir "Config"
$TemplateDir = Join-Path $RepoRoot "Templates\UE5_Config_Leger"

if (-not (Test-Path $ConfigDir)) {
    New-Item -ItemType Directory -Path $ConfigDir -Force | Out-Null
}

Copy-Item (Join-Path $TemplateDir "DefaultScalability.ini") (Join-Path $ConfigDir "DefaultScalability.ini") -Force

$TargetEngineIni = Join-Path $ConfigDir "DefaultEngine.ini"
$TemplateEngineContent = Get-Content (Join-Path $TemplateDir "DefaultEngine.ini") -Raw

if (Test-Path $TargetEngineIni) {
    $Existing = Get-Content $TargetEngineIni -Raw
    if ($Existing -notmatch "r\.DynamicGlobalIlluminationMethod=0") {
        Add-Content -Path $TargetEngineIni -Value "`r`n$TemplateEngineContent"
        Write-Host "Paramètres légers ajoutés à $TargetEngineIni"
    } else {
        Write-Host "Paramètres légers déjà présents dans $TargetEngineIni"
    }
} else {
    Set-Content -Path $TargetEngineIni -Value $TemplateEngineContent
    Write-Host "Créé $TargetEngineIni"
}
