import time
from typing import Any, Dict


class Dashboard:
    """Service adapter for AK OS dashboard state."""

    def __init__(self):
        self.start_time = time.time()
        self.name = "Dashboard"

    def health(self) -> Dict[str, Any]:
        return {
            "status": "online",
            "service": self.name,
            "uptime_seconds": round(time.time() - self.start_time, 2)
        }

    def snapshot(self) -> Dict[str, Any]:
        payload = {
            "name": "AK OS Dashboard",
            "status": "online",
            "uptime_seconds": round(time.time() - self.start_time, 2),
        }
        try:
            from core.governance import governance

            payload["governance"] = governance.dashboard_snapshot()
        except Exception:
            pass
        return payload

    def service_shutdown(self):
        return "Dashboard service stopped"
