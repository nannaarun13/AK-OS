#!/usr/bin/env bash
set -euo pipefail

# Usage: start-helper.sh <venv_path> <project_path> [port]
VENV_PATH="$1"
PROJECT_PATH="$2"
PORT="${3:-7002}"

cd "$PROJECT_PATH"

echo "WSL helper: checking for processes on port $PORT"
pids=$(ss -lptn 2>/dev/null | awk -v port=":$PORT" '$4 ~ port { match($0, /pid=([0-9]+)/, a); if (a[1]) print a[1] }' | sort -u)
if [ -n "$pids" ]; then
  echo "Killing WSL PIDs: $pids"
  for p in $pids; do
    kill -TERM "$p" 2>/dev/null || kill -KILL "$p" 2>/dev/null || true
  done
  sleep 1
fi

PYTHON_BIN="python"

if [ -f "$VENV_PATH/bin/activate" ]; then
  # shellcheck disable=SC1090
  source "$VENV_PATH/bin/activate"
  PYTHON_BIN="$VENV_PATH/bin/python"
fi

echo "Starting uvicorn in $PROJECT_PATH (port $PORT)"
exec "$PYTHON_BIN" -m uvicorn run:app --reload --host 0.0.0.0 --port "$PORT"
