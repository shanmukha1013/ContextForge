param(
    [int]$Port = 8000
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
}

$env:PYTHONPATH = Join-Path $root "backend"
python -m uvicorn app.main:create_app --factory --host 0.0.0.0 --port $Port --reload --app-dir backend
