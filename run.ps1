# Pulse v2 - Windows PowerShell Automatic Setup & Runner
$OutputEncoding = [System.Text.Encoding]::UTF8
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

Write-Host "========================================================" -ForegroundColor Cyan
Write-Host "       ⚡ Pulse v2 - Personal Control Center ⚡" -ForegroundColor Yellow
Write-Host "            PowerShell Automated Setup & Runner" -ForegroundColor Cyan
Write-Host "========================================================" -ForegroundColor Cyan
Write-Host ""

# Find Python executable
$pythonExe = (Get-Command python -ErrorAction SilentlyContinue).Source
if (-not $pythonExe) {
    $pythonExe = (Get-Command py -ErrorAction SilentlyContinue).Source
}

if (-not $pythonExe) {
    Write-Host "[ERROR] Python was not found in PATH! Please install Python 3.10+." -ForegroundColor Red
    Read-Host "Press Enter to exit..."
    exit 1
}

# Create Virtual Environment if not exists
if (-not (Test-Path ".venv")) {
    Write-Host "[INFO] Creating Python virtual environment in .venv..." -ForegroundColor Green
    & $pythonExe -m venv .venv
}

$venvPython = ".\.venv\Scripts\python.exe"
$venvPip = ".\.venv\Scripts\pip.exe"

# Install Requirements
Write-Host "[INFO] Installing / verifying dependencies..." -ForegroundColor Green
& $venvPip install -r requirements.txt --quiet

# Apply Migrations
Write-Host "[INFO] Running database migrations..." -ForegroundColor Green
& $venvPython manage.py migrate --noinput

# Seed Demo Data
& $venvPython seed_demo_data.py

Write-Host ""
Write-Host "========================================================" -ForegroundColor Cyan
Write-Host "  ✅ Pulse v2 is ready!" -ForegroundColor Green
Write-Host "  🌐 Web App:     http://127.0.0.1:8000" -ForegroundColor White
Write-Host "  🔑 Admin Panel:  http://127.0.0.1:8000/admin/" -ForegroundColor White
Write-Host "  👤 Username:     demo" -ForegroundColor Yellow
Write-Host "  🔒 Password:     demo1234" -ForegroundColor Yellow
Write-Host "========================================================" -ForegroundColor Cyan
Write-Host ""

# Launch Browser
Start-Process "http://127.0.0.1:8000"

# Start Server
& $venvPython manage.py runserver 127.0.0.1:8000
