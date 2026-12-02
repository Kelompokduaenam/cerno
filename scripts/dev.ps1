param(
    [Parameter(Mandatory=$true)]
    [ValidateSet('api','worker','frontend','storage','check','cleanup','test','stop-database')]
    [string]$Service
)
$ErrorActionPreference = 'Stop'
$repoDir = Split-Path -Parent $PSScriptRoot
$apiDir = Join-Path $repoDir 'apps/api'
$pythonExe = Join-Path $apiDir '.venv/Scripts/python.exe'
if ($Service -eq 'frontend') {
    Push-Location (Join-Path $repoDir 'apps/frontend')
    try { & npm.cmd run dev; exit $LASTEXITCODE } finally { Pop-Location }
}
if ($Service -eq 'storage') {
    & azurite.cmd --location (Join-Path $repoDir '.local/azurite') --silent --disableTelemetry
    exit $LASTEXITCODE
}
if (-not (Test-Path -LiteralPath $pythonExe)) { throw 'Buat virtualenv apps/api/.venv sesuai panduan lokal.' }
if ($Service -eq 'stop-database') {
    & $pythonExe (Join-Path $PSScriptRoot 'setup_local.py') --stop
    exit $LASTEXITCODE
}
Push-Location $apiDir
try {
    switch ($Service) {
        'api' { & $pythonExe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log }
        'worker' { & $pythonExe -m app.ocr.worker }
        'check' { & $pythonExe -m app.preflight }
        'cleanup' { & $pythonExe -m app.maintenance }
        'test' {
            # Run in a child with a selected dotenv, without changing the caller's env.
            & $pythonExe (Join-Path $PSScriptRoot 'test_local.py')
        }
    }
    exit $LASTEXITCODE
} finally { Pop-Location }
