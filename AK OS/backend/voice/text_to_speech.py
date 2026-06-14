import threading
import queue
import logging
from typing import Optional

# Lazy import
pyttsx3 = None


class TextToSpeech:

    def __init__(self):
        self.logger = logging.getLogger("AKOS.TextToSpeech")

        self._queue: "queue.Queue[Optional[str]]" = queue.Queue()
        self._lock = threading.RLock()

        self._worker: Optional[threading.Thread] = None
        self._running = False

        self._last_speech = ""
        self.total_spoken = 0

    # =====================================
    # WORKER
    # =====================================

    def _worker_loop(self) -> None:
        global pyttsx3

        if pyttsx3 is None:
            try:
                import pyttsx3 as _pyttsx3
                pyttsx3 = _pyttsx3
            except Exception:
                self.logger.error("pyttsx3 not installed.")
                return

        try:
            engine = pyttsx3.init()

            engine.setProperty("rate", 170)
            engine.setProperty("volume", 1.0)

            try:
                voices = engine.getProperty("voices")

                if voices:
                    engine.setProperty("voice", voices[0].id)

            except Exception:
                pass

        except Exception as exc:
            self.logger.error("TTS init failed: %s", exc)
            return

        while self._running:
            text = self._queue.get()

            if text is None:
                break

            try:
                engine.say(text)
                engine.runAndWait()

            except Exception as exc:
                self.logger.error("TTS Engine Error: %s", exc)

            finally:
                self._queue.task_done()

    # =====================================
    # WORKER START
    # =====================================

    def _ensure_worker(self):
        with self._lock:

            if (
                not self._running
                or self._worker is None
                or not self._worker.is_alive()
            ):

                self._running = True

                self._worker = threading.Thread(
                    target=self._worker_loop,
                    name="AKOS-TTS-Worker",
                    daemon=True
                )

                self._worker.start()

    # =====================================
    # SPEAK
    # =====================================

    def speak_async(self, text: str):

        if not text:
            return

        text = str(text).strip()

        if not text:
            return

        with self._lock:

            if (
                text == self._last_speech
                and not self._queue.empty()
            ):
                return

            self._last_speech = text
            self.total_spoken += 1

        self._ensure_worker()

        self._queue.put(text)

    def speak(self, text: str):
        self.speak_async(text)

    # =====================================
    # STOP
    # =====================================

    def stop_speaking(self):

        with self._lock:

            while not self._queue.empty():

                try:
                    self._queue.get_nowait()
                    self._queue.task_done()

                except queue.Empty:
                    break

            self._last_speech = ""

    # =====================================
    # STATUS
    # =====================================

    def is_speaking(self) -> bool:

        with self._lock:

            return (
                self._running
                and self._worker is not None
                and self._worker.is_alive()
                and not self._queue.empty()
            )

    # =====================================
    # VOICE
    # =====================================

    def set_voice(self, voice_name: str):

        self.logger.info(
            "Voice selection requested: %s",
            voice_name
        )

    # =====================================
    # HEALTH
    # =====================================

    def health(self):

        return {
            "status": "online",
            "service": "text_to_speech",
            "pyttsx3": pyttsx3 is not None,
            "worker_alive": (
                self._worker is not None
                and self._worker.is_alive()
            ),
            "queue_size": self._queue.qsize(),
            "total_spoken": self.total_spoken
        }

    # =====================================
    # SHUTDOWN
    # =====================================

    def service_shutdown(self):

        self.stop_speaking()

        with self._lock:
            self._running = False
            self._queue.put(None)

        return "TextToSpeech service stopped"


from core.lazy import LazyProxy

tts = LazyProxy(TextToSpeech)


def speak(text):
    tts.speak(text)


def speak_async(text):
    tts.speak_async(text)


def stop_speaking():
    tts.stop_speaking()


def is_speaking():
    return tts.is_speaking()


def set_voice(voice_name):
    tts.set_voice(voice_name)