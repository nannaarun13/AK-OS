param(
    [string]$WslVenvPath = "/home/arun/heavy-ai-env",
    [string]$ProjectPath = "/mnt/c/Users/ARUN/heavy-ai-os/backend"
)

Write-Host "Starting AK OS backend via WSL"
# First, check and free the port on Windows if occupied
$port = 7002
try {
    $conn = Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue
    if ($conn) {
        $pid = $conn.OwningProcess
        Write-Host "Found Windows process using port $port: PID $pid — stopping"
        Stop-Process -Id $pid -Force -ErrorAction SilentlyContinue
    }
} catch {
    Write-Host "Could not query Windows TCP connections: $_"
}

# Then ensure no WSL process is listening on the same port
Write-Host "Checking WSL for processes using port $port"
Write-Host "Invoking WSL helper script to stop WSL listeners and start backend"
$wslHelper = "/mnt/c/Users/ARUN/heavy-ai-os/backend/start-helper.sh"
wsl bash -lc "/mnt/c/Users/ARUN/heavy-ai-os/backend/start-helper.sh '$WslVenvPath' '$ProjectPath' $port"
