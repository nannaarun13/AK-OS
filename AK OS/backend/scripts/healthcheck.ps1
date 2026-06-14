param(
    [string]$BackendPath = "C:\Users\ARUN\heavy-ai-os\backend",
    [string]$BaseUrl = "http://localhost:7002"
)

$ErrorActionPreference = "Continue"

function Resolve-Python {
    param([string]$ProjectPath)

    $venvPython = Join-Path $ProjectPath "venv\Scripts\python.exe"
    if (Test-Path $venvPython) {
        return $venvPython
    }

    $backendVenvPython = Join-Path $ProjectPath "backend\venv\Scripts\python.exe"
    if (Test-Path $backendVenvPython) {
        return $backendVenvPython
    }

    return "python"
}

Set-Location $BackendPath
$python = Resolve-Python -ProjectPath $BackendPath

Write-Host "Compiling AK OS Python modules..."
$folders = @(
    "ai",
    "agents",
    "automation",
    "core",
    "plugins",
    "memory",
    "api",
    "vision",
    "voice"
)

foreach ($folder in $folders) {
    if (Test-Path $folder) {
        & $python -m compileall $folder
    }
}

Write-Host "Checking installed packages..."
& $python -m pip check

Write-Host "Checking API health if server is running..."
try {
    $health = Invoke-RestMethod -Uri "$BaseUrl/health" -Method Get -TimeoutSec 5
    $health | ConvertTo-Json -Depth 5
} catch {
    Write-Host "API health endpoint not reachable at $BaseUrl/health"
}

Write-Host "AK OS health check complete"
