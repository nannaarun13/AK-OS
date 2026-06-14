import logging
import time

from core.logger import (
    log_agent,
    log_voice,
    log_error
)

from core.audit_logger import (
    audit_logger
)

try:
    from voice.voice_router import VoiceRouter
except ImportError:
    from voice_router import VoiceRouter


class VoiceAgent:
    """
    AK OS Voice Agent
    Wrapper around VoiceRouter
    with monitoring, logging,
    audit trail and metrics.
    """

    def __init__(self):
        self.logger = logging.getLogger("AKOS.VoiceAgent")
        self.router = VoiceRouter()
        self.started = False
        self.start_time = time.time()
        self.commands_processed = 0
        self.last_command = None

        log_agent("VoiceAgent", "Initialized")

    def start(self) -> bool:
        try:
            self.router.start()
            self.started = True
            audit_logger.write("voice_started", {})
            log_voice("Voice system started")
            return True
        except Exception as e:
            log_error(str(e))
            return False

    def stop(self) -> bool:
        try:
            self.router.stop()
            self.started = False
            audit_logger.write("voice_stopped", {})
            log_voice("Voice system stopped")
            return True
        except Exception as e:
            log_error(str(e))
            return False

    def listen(self) -> str | None:
        try:
            result = self.router.listen()
            if result:
                self.commands_processed += 1
                self.last_command = result
                audit_logger.write("voice_input", {"text": str(result)[:300]})
            return result
        except Exception as e:
            log_error(str(e))
            return None

    def run(self, command: str) -> str:
        try:
            self.commands_processed += 1
            self.last_command = command
            audit_logger.write("voice_command", {"command": command})
            log_voice(f"Command: {command}")
            return self.router.process_command(command)
        except Exception as e:
            log_error(str(e))
            return str(e)

    def wake_word(self) -> str:
        return "AK OS"

    def status(self) -> dict:
        return {
            "running": self.started,
            "wake_word": self.wake_word(),
            "commands": self.commands_processed
        }

    def health(self) -> dict:
        return {
            "status": "online",
            "service": "voice_agent",
            "router_available": self.router is not None,
            "running": self.started,
            "uptime": round(time.time() - self.start_time, 2),
            "commands_processed": self.commands_processed,
            "last_command": self.last_command
        }

    def service_shutdown(self) -> str:
        self.stop()
        audit_logger.write("voice_shutdown", {})
        return "VoiceAgent service stopped"


# Singleton / LazyProxy wrapper
try:
    from core.lazy import LazyProxy
    voice_agent = LazyProxy(VoiceAgent)
except Exception:
    voice_agent = VoiceAgent()


if __name__ == "__main__":
    agent = VoiceAgent()
    print(agent.health())
    print(agent.status())

    if agent.start():
        try:
            while True:
                cmd = agent.listen()
                if cmd:
                    print(agent.run(cmd))
        except KeyboardInterrupt:
            print("Stopping VoiceAgent...")
            agent.stop()
            print(agent.health())
