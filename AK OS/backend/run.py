import os
import sys
import time
import logging
import json
import threading
import traceback
from datetime import datetime
from pathlib import Path
from typing import Dict, Any

from fastapi import FastAPI
from fastapi.responses import JSONResponse, Response, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Prometheus metrics (optional)
try:
    from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
    PROMETHEUS_AVAILABLE = True
    http_requests_total = Counter("akos_http_requests_total", "Total HTTP requests handled")
    tts_requests_total = Counter("akos_tts_requests_total", "Total TTS speak requests")
except Exception:
    PROMETHEUS_AVAILABLE = False
    http_requests_total = None
    tts_requests_total = None

# =========================================
# LOGGING SYSTEM
# =========================================
logger = logging.getLogger("AKOS.StartupManager")
if not logger.handlers:
    class JsonFormatter(logging.Formatter):
        def format(self, record):
            payload = {
                "timestamp": self.formatTime(record, datefmt="%Y-%m-%dT%H:%M:%S"),
                "level": record.levelname,
                "logger": record.name,
                "message": record.getMessage(),
            }
            if record.exc_info:
                payload["exc_info"] = self.formatException(record.exc_info)
            return json.dumps(payload, ensure_ascii=False)

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    logger.addHandler(handler)
logger.setLevel(logging.INFO)
logger.propagate = False

from core.security import is_safe

try:
    from core.governance import governance
except Exception as e:
    logger.warning("Governance module unavailable: %s", e)
    governance = None

try:
    from core.audit_logger import audit_logger
except Exception as e:
    logger.warning("AuditLogger unavailable, using DummyAudit: %s", e)
    class DummyAudit:
        def write(self, *args, **kwargs): pass
        def security(self, *args, **kwargs): pass
    audit_logger = DummyAudit()

# =========================================
# FASTAPI APP
# =========================================
app = FastAPI(title="AK OS", version="3.0.0", description="Production AI Operating System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")

FRONTEND_DIR = Path(__file__).resolve().parent / "frontend"

# =========================================
# SERVICE REGISTRY
# =========================================
class ServiceRegistry:
    def __init__(self):
        self._services: Dict[str, Any] = {}
        self._lock = threading.RLock()
        self._uptime: Dict[str, float] = {}

    def register_service(self, name: str, instance: Any):
        with self._lock:
            self._services[name] = instance
            self._uptime[name] = time.time()
            logger.info(f"[REGISTER] {name} registered.")

    def unregister_service(self, name: str):
        with self._lock:
            if name in self._services:
                del self._services[name]
                del self._uptime[name]
                logger.info(f"[UNREGISTER] {name} unregistered.")

    def get_service(self, name: str):
        with self._lock:
            return self._services.get(name)

    def list_services(self):
        with self._lock:
            return list(self._services.keys())

    def uptime(self, name: str) -> float:
        with self._lock:
            return round(time.time() - self._uptime.get(name, time.time()), 2)

registry = ServiceRegistry()
watchdog_stop_event = threading.Event()
watchdog_thread = None

# =========================================
# IMPORT AGENTS
# =========================================
def import_agents():
    imports = {}
    def _do_imports():
        try:
            from agents.memory_agent import MemoryAgent
            imports["MemoryAgent"] = MemoryAgent
        except Exception as e:
            logger.warning("Import MemoryAgent failed: %s", e)
        try:
            from agents.browser_agent import BrowserAgent
            imports["BrowserAgent"] = BrowserAgent
        except Exception as e:
            logger.warning("Import BrowserAgent failed: %s", e)
        try:
            from agents.orchestrator_agent import orchestrator
            imports["OrchestratorAgent"] = orchestrator
        except Exception as e:
            logger.warning("Import OrchestratorAgent failed: %s", e)
        try:
            from voice.voice_agent import VoiceAgent
            imports["VoiceAgent"] = VoiceAgent
        except Exception as e:
            logger.warning("Import VoiceAgent failed: %s", e)
    t = threading.Thread(target=_do_imports, name="AKOS-ImportAgents", daemon=True)
    t.start()
    t.join(timeout=10)
    if t.is_alive():
        logger.error("import_agents timed out after 10s")
    keys = ["MemoryAgent", "BrowserAgent", "OrchestratorAgent", "VoiceAgent"]
    return {k: imports.get(k) for k in keys}

# =========================================
# HEALTH CHECK
# =========================================
def check_health(name: str, instance: Any) -> Dict[str, Any]:
    try:
        if instance is None:
            return {"service": name, "status": "unavailable"}
        if hasattr(instance, "health"):
            return instance.health()
        return {"service": name, "status": "unknown"}
    except Exception as e:
        logger.error(f"[HEALTH ERROR] {name}: {e}")
        return {"service": name, "status": "error", "error": str(e)}

def monitor_services():
    return {name: check_health(name, registry.get_service(name)) for name in registry.list_services()}

# =========================================
# STARTUP SEQUENCE
# =========================================
def startup_sequence():
    audit_logger.write("system_boot", {"time": str(datetime.now())})
    if governance:
        summary = governance.summary()
        audit_logger.constitution_loaded(summary)
        logger.info(
            "Constitution active: %s (%s)",
            summary.get("version"),
            summary.get("status"),
        )
    logger.info("AK OS PRODUCTION BOOT SEQUENCE INITIATED")
    classes = import_agents()
    for name, cls in classes.items():
        if cls is None:
            logger.warning(f"[SKIP] {name} not available.")
            continue
        instance = cls if not isinstance(cls, type) else cls()
        registry.register_service(name, instance)
        logger.info(f"[OK] {name} initialized.")

# =========================================
# ROUTES
# =========================================
class ChatRequest(BaseModel):
    query: str


class AmendmentRequest(BaseModel):
    summary: str
    proposer: str = "user"

@app.get("/")
def root():
    return {
        "name": "AK OS",
        "version": "3.0.0",
        "status": "online",
        "timestamp": str(datetime.now()),
        "services": registry.list_services(),
        "governance_ui": "/governance/ui",
    }

@app.post("/chat")
def chat(req: ChatRequest):
    logger.info("[CHAT] query=%s", req.query)
    if not is_safe(req.query):
        audit_logger.security({"query": req.query})
        return {"status": "blocked", "message": "Blocked by AK OS Security"}
    orchestrator = registry.get_service("OrchestratorAgent")
    if not orchestrator:
        return {"status": "error", "message": "Orchestrator offline"}
    result = orchestrator.run(req.query)
    response = {"query": req.query, "result": result}
    if governance:
        response["governance"] = {
            "action_class": "executed",
            "constitution_version": governance.version,
        }
    return response


@app.get("/governance")
def governance_status():
    if not governance:
        return {"status": "unavailable", "message": "Governance module not loaded"}
    return {"status": "active", **governance.summary()}


@app.post("/governance/amendments")
def propose_amendment(req: AmendmentRequest):
    if not governance:
        return {"status": "error", "message": "Governance module not loaded"}
    entry = governance.propose_amendment(req.summary, req.proposer)
    return {"status": "proposed", "amendment": entry}


@app.get("/governance/dashboard")
def governance_dashboard():
    if not governance:
        return {"status": "unavailable", "message": "Governance module not loaded"}
    return governance.dashboard_snapshot(services=monitor_services())


@app.get("/governance/ui")
def governance_ui():
    page = FRONTEND_DIR / "governance.html"
    if not page.exists():
        return {"status": "error", "message": "Governance UI not found"}
    return FileResponse(page)


@app.get("/health")
def health():
    payload = {"status": "online", "timestamp": str(datetime.now()), "services": monitor_services()}
    if governance:
        payload["constitution_version"] = governance.version
    return payload

# =========================================
# MAIN
# =========================================
def main():
    startup_sequence()
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=7003)

if __name__ == "__main__":
    main()