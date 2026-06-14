# Running the AK OS Backend

AK OS backend entrypoint: `run:app`

Default port: `7002`

## Windows Quickstart

From PowerShell:

```powershell
cd C:\Users\ARUN\heavy-ai-os\backend
py -3.11 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m uvicorn run:app --reload --host 0.0.0.0 --port 7002
```

If you already have a working virtual environment, activate it and run the same `uvicorn run:app` command.

## WSL Quickstart

```bash
cd /mnt/c/Users/ARUN/heavy-ai-os/backend
python3.11 -m venv /home/arun/heavy-ai-env
source /home/arun/heavy-ai-env/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m uvicorn run:app --reload --host 0.0.0.0 --port 7002
```

From Windows PowerShell through WSL:

```powershell
.\start-windows.ps1
```

## Verify

Open:

- `http://localhost:7002/`
- `http://localhost:7002/health`
- `http://localhost:7002/dashboard`

Test command routing:

```bash
curl -sS "http://localhost:7002/ask?prompt=memory%20stats"
curl -sS "http://localhost:7002/ask?prompt=system%20status"
curl -X POST "http://localhost:7002/chat" -H "Content-Type: application/json" -d "{\"query\":\"open chatgpt\"}"
curl -X POST "http://localhost:7002/ask" -H "Content-Type: application/json" -d "{\"prompt\":\"latest file\"}"
```

## Optional Services

- Ollama: start separately with `ollama serve`.
- Mobile bridge: `python -m uvicorn mobile_api:app --reload --host 0.0.0.0 --port 7003`
- Cloud memory bridge: `python -m uvicorn cloud_server:app --reload --host 0.0.0.0 --port 7004`

## Troubleshooting

- Port already in use on Windows:

```powershell
Get-NetTCPConnection -LocalPort 7002 | Select-Object LocalAddress,LocalPort,OwningProcess
Stop-Process -Id <PID> -Force
```

- Port already in use on WSL:

```bash
ss -lptn | grep 7002
kill <PID>
```

- Voice, desktop, browser automation, OCR, and cloud dependencies are optional at import time. Missing packages should produce clear unavailable messages instead of blocking AK OS startup.
