from datetime import datetime

from fastapi import FastAPI
from pydantic import BaseModel

try:
    from agents.orchestrator_agent import OrchestratorAgent
except ImportError:
    from backend.agents.orchestrator_agent import OrchestratorAgent

app = FastAPI(
    title="AK OS Mobile API",
    version="1.0.1"
)
try:
    from core.lazy import LazyProxy

    def _make_orchestrator():
        from agents.orchestrator_agent import OrchestratorAgent as _O
        return _O()

    orchestrator = LazyProxy(_make_orchestrator)
except Exception:
    orchestrator = OrchestratorAgent()


class MobileCommand(BaseModel):
    command: str
    device_id: str | None = None
    language: str | None = None


@app.get("/status")
def status():
    return {
        "name": "AK OS Mobile Bridge",
        "status": "online",
        "orchestrator": True,
        "time": datetime.now().isoformat()
    }


@app.post("/command")
def command(data: MobileCommand):
    text = str(data.command or "").strip()

    if not text:
        return {
            "status": "error",
            "response": "Command cannot be empty."
        }

    response = orchestrator.run(text)

    return {
        "status": "success",
        "device_id": data.device_id,
        "language": data.language,
        "command": text,
        "response": response
    }


@app.get("/command")
def command_get(command: str):
    response = orchestrator.run(command)

    return {
        "status": "success",
        "command": command,
        "response": response
    }
