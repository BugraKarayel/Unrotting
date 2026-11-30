# Unrotting.exe olusturur: dist\Unrotting.exe
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
if (-not (Test-Path .venv\Scripts\python.exe)) {
    python -m venv .venv
    .\.venv\Scripts\python -m pip install -r requirements.txt
}
.\.venv\Scripts\python make_icon.py
$ErrorActionPreference = "Continue"  # PyInstaller logs to stderr
.\.venv\Scripts\python -m PyInstaller --noconfirm --clean --onefile --windowed `
    --name Unrotting --icon assets\unrotting.ico `
    --collect-submodules comtypes --collect-all uiautomation `
    run.py
if ($LASTEXITCODE -ne 0) { throw "PyInstaller basarisiz" }
Write-Host "Hazir: $PSScriptRoot\dist\Unrotting.exe"
