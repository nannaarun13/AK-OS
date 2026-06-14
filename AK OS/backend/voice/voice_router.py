import sys
import threading
import logging
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional

# AK OS imports
from core.logger import (
    log_voice,
    log_error,
    log_agent
)
from core.audit_logger import (
    audit_logger
)

# Speech recognition
try:
    import speech_recognition as sr
except ImportError:
    sr = None

# Text-to-speech
try:
    from voice.text_to_speech import speak, stop_speaking
except ImportError:
    def speak(text: str) -> None:
        print(f"[TTS Fallback] {text}")

    def stop_speaking() -> None:
        print("[TTS Fallback] Stopped speaking")


class IntentNormalizer:
    def __init__(self) -> None:
        self.aliases: Dict[str, list[str]] = {
            "open": ["open", "start", "launch"],
            "close": ["close", "stop", "kill"],
            "youtube": ["youtube", "यूट्यूब", "యూట్యూబ్"],
            "gmail": ["gmail", "जीमेल", "జీమెయిల్"],
            "chrome": ["chrome", "क्रोम", "క్రోమ్"],
            "vscode": ["vscode", "visual studio code", "वीएसकोड", "విస్కోడ్"],
            "calculator": ["calculator", "calc", "कैलकुलेटर", "క్యాలిక్యులేటర్"],
            "whatsapp": ["whatsapp", "व्हाट्सएप", "వాట్సాప్"]
        }

    def normalize(self, command: str) -> str:
        cmd = command.lower().strip()
        for key, values in self.aliases.items():
            for alias in values:
                if alias in cmd:
                    cmd = cmd.replace(alias, key)
        return cmd


class VoiceRouter:
    def __init__(self) -> None:
        self.logger = logging.getLogger("AKOS.VoiceRouter")
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter("%(asctime)s [%(levelname)s] VoiceRouter: %(message)s")
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
        self.logger.setLevel(logging.INFO)

        try:
            from agents.orchestrator_agent import OrchestratorAgent
            self.orchestrator = OrchestratorAgent()
        except Exception as e:
            self.logger.error(f"Failed to initialize OrchestratorAgent: {e}")
            self.orchestrator = None

        self.recognizer = sr.Recognizer() if sr else None
        try:
            self.microphone = sr.Microphone() if sr else None
        except Exception as e:
            self.logger.error(f"Microphone initialization failed: {e}")
            self.microphone = None

        self.history_file: Path = Path("voice_history.json")
        self.command_history: list[Dict[str, Any]] = []
        self.wake_words: list[str] = ["ak os", "assistant", "copilot"]
        self.lock = threading.RLock()
        self.commands_processed: int = 0
        self.last_command: Optional[str] = None
        self.session_started: str = datetime.now().isoformat()
        self.active: bool = False
        self.load_history()

        if self.command_history:
            self.last_command = self.command_history[-1].get("command")

    def listen(self) -> str:
        if not self.recognizer or not self.microphone:
            self.logger.error("SpeechRecognition not available.")
            return ""
        with self.microphone as source:
            try:
                self.recognizer.adjust_for_ambient_noise(source)
                audio = self.recognizer.listen(source)
                text = self.recognizer.recognize_google(audio, language="en-IN")
                return text.lower().strip()
            except Exception as e:
                self.logger.error(f"Listening error: {e}")
                return ""

    def process_command(self, command: str) -> str:
        normalizer = IntentNormalizer()
        normalized = normalizer.normalize(command)

        with self.lock:
            self.command_history.append({
                "command": normalized,
                "timestamp": datetime.now().isoformat()
            })
            self.last_command = normalized
            self.commands_processed += 1
            self.save_history()

        audit_logger.write("voice_router", {"command": normalized})
        log_voice(normalized)
        log_agent("VoiceRouter", normalized)

        response = ""
        if self.orchestrator:
            try:
                response = self.orchestrator.run(normalized)
            except Exception as e:
                log_error(f"Orchestrator error: {e}")
                response = f"Error processing command: {e}"

        return response

    def save_history(self) -> None:
        try:
            with open(self.history_file, "w", encoding="utf-8") as f:
                json.dump(self.command_history, f, indent=2)
        except Exception as e:
            self.logger.error(f"Failed to save history: {e}")

    def load_history(self) -> None:
        if self.history_file.exists():
            try:
                with open(self.history_file, "r", encoding="utf-8") as f:
                    self.command_history = json.load(f)
            except Exception as e:
                self.logger.error(f"Failed to load history: {e}")
                self.command_history = []

    def start(self) -> None:
        speak("Voice Router started. Always listening.")
        self.logger.info("VoiceRouter listening loop started.")
        self.active = True
        try:
            while self.active:
                command = self.listen()
                if not command:
                    continue
                if command in ["exit", "quit", "stop os", "shutdown system"]:
                    speak("Shutting down AK OS voice router.")
                    break
                response = self.process_command(command)
                if response:
                    speak(str(response))
        except KeyboardInterrupt:
            self.logger.info("VoiceRouter interrupted by user.")
        finally:
            self.stop()

    def stop(self) -> None:
        stop_speaking()
        self.active = False
        self.logger.info("VoiceRouter stopped listening.")

    def health(self) -> Dict[str, Any]:
        return {
            "status": "active" if self.recognizer else "inactive",
            "service": "voice_router",
            "speech_recognition": bool(sr),
            "active": self.active,
            "history_count": len(self.command_history),
            "commands_processed": self.commands_processed,
            "last_command": self.last_command,
            "wake_words": self.wake_words,
            "session_started": self.session_started
        }

    def service_shutdown(self) -> str:
        self.stop()
        return "VoiceRouter service shutdown completed."


if __name__ == "__main__":
    router = VoiceRouter()
    router.start()
