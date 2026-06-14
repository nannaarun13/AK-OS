import time
from typing import Any, Dict


class APIServer:
    """Service adapter representing the FastAPI API layer."""

    def __init__(self):
        self.start_time = time.time()
        self.name = "APIServer"

    def health(self) -> Dict[str, Any]:
        return {
            "status": "online",
            "service": self.name,
            "uptime_seconds": round(time.time() - self.start_time, 2)
        }

    def service_shutdown(self):
        return "API service stopped"
