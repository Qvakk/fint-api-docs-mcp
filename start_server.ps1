Write-Host "Starting FINT API Docs MCP Server..." -ForegroundColor Green
Write-Host "=====================================" -ForegroundColor Green
try {
    $pythonVersion = python --version 2>&1
    if ($LASTEXITCODE -ne 0) { throw "Python not found" }
    Write-Host "Found Python: $pythonVersion" -ForegroundColor Cyan
} catch {
    Write-Host "Error: Python is not installed or not in PATH" -ForegroundColor Red
    pause; exit 1
}
Write-Host "Checking dependencies..." -ForegroundColor Cyan
try {
    python -c "import fastapi" 2>&1 | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "FastAPI not found" }
} catch {
    Write-Host "Installing dependencies..." -ForegroundColor Cyan
    pip install -r requirements.txt
}
Write-Host "Starting server..." -ForegroundColor Cyan
python -m app.main
