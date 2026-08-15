# Build Fruit Cutter into dist\FruitCutter\
# Usage: .\build.ps1

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$python = ".\.venv\Scripts\python.exe"
if (-not (Test-Path $python)) {
    Write-Error "Virtualenv not found. Create it first with: py -3.11 -m venv .venv"
}

Write-Host "Installing/updating PyInstaller..."
& $python -m pip install --upgrade pip
& $python -m pip install --upgrade -r .\requirements.txt -r .\requirements-build.txt
& $python -m pip install --upgrade pyinstaller

if (-not (Test-Path ".\assets\models\hand_landmarker.task")) {
    Write-Host "Hand model missing; it will download on first run if needed."
}

Write-Host "Cleaning previous build folders..."
Remove-Item -Recurse -Force .\build -ErrorAction SilentlyContinue
Remove-Item -Recurse -Force .\dist\FruitCutter -ErrorAction SilentlyContinue

Write-Host "Building FruitCutter.exe (this can take several minutes)..."
& $python -m PyInstaller --noconfirm .\fruit_cutter.spec
if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller failed with exit code $LASTEXITCODE"
}

$releaseDir = ".\release"
New-Item -ItemType Directory -Force -Path $releaseDir | Out-Null
$zipPath = Join-Path $releaseDir "FruitCutter-Windows.zip"
if (Test-Path $zipPath) {
    Remove-Item $zipPath -Force
}

Write-Host "Creating zip package..."
Compress-Archive -Path ".\dist\FruitCutter\*" -DestinationPath $zipPath -Force

Write-Host ""
Write-Host "Build complete."
Write-Host "  Run locally:  .\dist\FruitCutter\FruitCutter.exe"
Write-Host "  Share zip:    $zipPath"
Write-Host ""
Write-Host "Players need a webcam for hand tracking. Mouse works if camera is unavailable."
