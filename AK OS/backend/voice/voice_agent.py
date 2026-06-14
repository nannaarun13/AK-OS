from typing import Dict, Any
import logging

logger = logging.getLogger("AKOS.VoiceAgent")

try:
    from voice.voice_router import VoiceRouter
except Exception as e:
    VoiceRouter = None
    logger.error(f"VoiceRouter import failed: {e}")


class VoiceAgent:
    """
    AK OS Voice Agent

    Responsibilities:
    - Manage VoiceRouter lifecycle
    - Start voice services
    - Stop voice services
    - Health monitoring
    - Shutdown handling
    """

    def __init__(self):
        self.router = None
        self.initialized = False

        if VoiceRouter:
            try:
                self.router = VoiceRouter()
                self.initialized = True

                logger.info(
                    "VoiceAgent initialized successfully."
                )

            except Exception as e:
                logger.error(
                    f"VoiceRouter initialization failed: {e}"
                )

    # =====================================
    # START
    # =====================================

    def start(self) -> str:

        if not self.router:
            return "VoiceRouter unavailable"

        try:
            logger.info(
                "Starting VoiceRouter..."
            )

            self.router.start()

            return "Voice system started"

        except Exception as e:

            logger.error(
                f"Voice start failed: {e}"
            )

            return f"Start failed: {e}"

    # =====================================
    # STOP
    # =====================================

    def stop(self) -> str:

        if not self.router:
            return "VoiceRouter unavailable"

        try:

            self.router.stop()

            logger.info(
                "Voice system stopped."
            )

            return "Voice system stopped"

        except Exception as e:

            logger.error(
                f"Voice stop failed: {e}"
            )

            return f"Stop failed: {e}"

    # =====================================
    # RESTART
    # =====================================

    def restart(self) -> str:

        try:

            self.stop()

            if VoiceRouter:
                self.router = VoiceRouter()

            self.start()

            return "Voice system restarted"

        except Exception as e:

            logger.error(
                f"Voice restart failed: {e}"
            )

            return f"Restart failed: {e}"

    # =====================================
    # STATUS
    # =====================================

    def status(self) -> Dict[str, Any]:

        return {
            "service": "voice_agent",
            "initialized": self.initialized,
            "router_loaded": self.router is not None
        }

    # =====================================
    # HEALTH
    # =====================================

    def health(self) -> Dict[str, Any]:

        if not self.router:

            return {
                "status": "offline",
                "service": "voice_agent",
                "router": False
            }

        try:

            router_health = self.router.health()

            return {
                "status": "online",
                "service": "voice_agent",
                "router": True,
                "details": router_health
            }

        except Exception as e:

            return {
                "status": "error",
                "service": "voice_agent",
                "error": str(e)
            }

    # =====================================
    # SHUTDOWN
    # =====================================

    def service_shutdown(self) -> str:

        try:

            self.stop()

            logger.info(
                "VoiceAgent shutdown completed."
            )

            return "VoiceAgent shutdown completed."

        except Exception as e:

            logger.error(
                f"Shutdown failed: {e}"
            )

            return f"Shutdown failed: {e}"


# =====================================
# SINGLETON INSTANCE
# =====================================

voice_agent = VoiceAgent()

# =====================================
# MODULE HELPERS
# =====================================

def start():
    return voice_agent.start()


def stop():
    return voice_agent.stop()


def restart():
    return voice_agent.restart()


def health():
    return voice_agent.health()


def service_shutdown():
    return voice_agent.service_shutdown()


# =====================================
# ENTRY POINT
# =====================================

if __name__ == "__main__":

    print(
        voice_agent.health()
    )

    voice_agent.start()