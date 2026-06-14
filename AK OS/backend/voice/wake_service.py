import threading
import logging
import os
from typing import Optional

logger = logging.getLogger("AKOS.WakeService")


def start_wake_service(server_url: Optional[str] = None, speak_response: bool = False):
    try:
        from .wake_listener import WakeListener
    except Exception as e:
        logger.warning("WakeListener not available: %s", e)
        return None

    server = server_url or os.getenv("AKOS_BACKEND_URL", "http://127.0.0.1:7002")

    def _run():
        try:
            listener = WakeListener(wake_words=["hey akos"], server_url=server, speak_response=speak_response)
            listener.listen_forever()
        except Exception as exc:
            logger.error("Wake listener error: %s", exc, exc_info=True)

    t = threading.Thread(target=_run, name="AKOS-WakeService", daemon=True)
    t.start()
    logger.info("Wake service started (daemon thread)")
    return t
