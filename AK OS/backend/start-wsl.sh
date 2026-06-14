#!/usr/bin/env bash
set -euo pipefail

# Start script for WSL/Ubuntu to run the backend
# Usage: ./start-wsl.sh

BASE_DIR="/mnt/c/Users/ARUN/heavy-ai-os/backend"
VENV_PATH="/home/arun/heavy-ai-env"
HOST="0.0.0.0"
PORT=7002

cd "$BASE_DIR"

PYTHON_BIN="python"

if [ -f "$VENV_PATH/bin/activate" ]; then
  # shellcheck disable=SC1090
  source "$VENV_PATH/bin/activate"
  PYTHON_BIN="$VENV_PATH/bin/python"
fi

echo "Checking for existing process listening on port $PORT (WSL)"
# Try to find a PID using ss; compatible fallback if format varies
existing_pids=$(ss -lptn 2>/dev/null | awk -v port=":$PORT" '$4 ~ port { match($0, /pid=([0-9]+)/, a); if (a[1]) print a[1] }' | sort -u)
if [ -n "$existing_pids" ]; then
  echo "Found existing PID(s): $existing_pids — killing them"
  for p in $existing_pids; do
    kill -TERM "$p" 2>/dev/null || kill -KILL "$p" 2>/dev/null || true
  done
  sleep 1
fi

echo "Starting AK OS backend from $BASE_DIR using venv $VENV_PATH"
exec "$PYTHON_BIN" -m uvicorn run:app --reload --host "$HOST" --port "$PORT"
