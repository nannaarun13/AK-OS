param(
    [string]$BackendPath = "C:\Users\ARUN\heavy-ai-os\backend",
    [int]$Port = 7002,
    [switch]$StartOllama
)

$ErrorActionPreference = "Stop"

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

if ($StartOllama) {
    Start-Process wsl -ArgumentList "ollama serve"
    Start-Sleep -Seconds 5
}

$python = Resolve-Python -ProjectPath $BackendPath
Write-Host "Starting AK OS backend on port $Port using $python"

& $python -m uvicorn run:app --reload --host 0.0.0.0 --port $Port
