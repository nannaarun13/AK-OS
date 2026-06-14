import time
from typing import Any, Dict


class ServiceMixin:
    """Provides default `health` and `service_shutdown` helpers for services.

    Agents can inherit this mixin to get a safe `health()` and `service_shutdown()`.
    """

    def __init__(self):
        self._started_at = time.time()

    def health(self) -> Dict[str, Any]:
        return {
            "status": "online",
            "service": getattr(self, "__class__", type(self)).__name__.lower(),
            "uptime_seconds": round(time.time() - getattr(self, "_started_at", time.time()), 2),
        }

    def service_shutdown(self) -> str:
        return f"{getattr(self, '__class__', type(self)).__name__} service stopped"
