"""Simple wake-word listener and client that posts audio to the AK OS voice API.

Usage:
    python wake_listener.py --wake "hey akos" --url http://127.0.0.1:7002 --speak

Notes:
- Uses `speech_recognition` for microphone capture and lightweight keyword spotting
- Records a short clip after the wake-word is detected and uploads it to `/voice/transcribe`
- Optionally sends the returned text to `/voice/speak` to hear responses

This is intentionally simple and designed to run on a laptop/desktop.
"""
import argparse
import logging
import os
import sys
import time
import tempfile

try:
    import requests
except Exception:
    requests = None

try:
    import speech_recognition as sr
except Exception:
    sr = None


logging.basicConfig(stream=sys.stdout, level=logging.INFO, format="%(asctime)s [%(levelname)s] WAKE: %(message)s")
logger = logging.getLogger("akos.wake")


class WakeListener:
    def __init__(self, wake_words, server_url="http://127.0.0.1:7002", speak_response=False, timeout=None):
        if sr is None:
            raise RuntimeError("speech_recognition is required for wake listener")

        self.wake_words = [w.lower().strip() for w in (wake_words or ["hey akos"]) if w]
        self.server_url = server_url.rstrip("/")
        self.speak_response = speak_response
        self.timeout = timeout
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()

    def _upload_audio(self, wav_bytes, filename="upload.wav"):
        if requests is None:
            logger.error("requests library is required to upload audio")
            return None

        files = {"file": (filename, wav_bytes, "audio/wav")}
        try:
            resp = requests.post(f"{self.server_url}/voice/transcribe", files=files, timeout=60)
            try:
                return resp.json()
            except Exception:
                logger.error("Non-JSON response from server: %s", resp.text)
                return None
        except Exception as e:
            logger.error("Failed to upload audio: %s", e)
            return None

    def _speak_text(self, text: str):
        if not text:
            return
        if requests is None:
            logger.error("requests missing; cannot call TTS")
            return
        try:
            resp = requests.post(f"{self.server_url}/voice/speak", json={"text": text}, timeout=10)
            logger.info("TTS response: %s", getattr(resp, "text", "(no-text)"))
        except Exception as e:
            logger.error("TTS call failed: %s", e)

    def listen_forever(self):
        logger.info("Starting wake-word listener; wake words: %s", ", ".join(self.wake_words))

        with self.microphone as source:
            # Calibrate for ambient noise
            try:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
            except Exception:
                pass

            start_time = time.time()
            while True:
                if self.timeout and (time.time() - start_time) > self.timeout:
                    logger.info("Timeout reached; exiting listener")
                    break

                try:
                    logger.debug("Listening for short phrase (keyword spotting)...")
                    audio = self.recognizer.listen(source, phrase_time_limit=3)
                    try:
                        text = self.recognizer.recognize_google(audio)
                        logger.info("Heard (spot): %s", text)
                    except sr.UnknownValueError:
                        continue
                    except Exception as e:
                        logger.debug("Spot recognition error: %s", e)
                        continue

                    lower = (text or "").lower()
                    if any(w in lower for w in self.wake_words):
                        logger.info("Wake word detected (%s). Recording command...", text)
                        # Record the follow-up command
                        audio2 = self.recognizer.listen(source, phrase_time_limit=8)
                        wav_bytes = audio2.get_wav_data()

                        # Upload
                        result = self._upload_audio(wav_bytes, filename=f"akos_cmd_{int(time.time())}.wav")
                        logger.info("Transcribe result: %s", result)

                        if result and isinstance(result, dict):
                            # result may contain 'result' or nested structure
                            payload = result.get("result") or result.get("response") or result
                            # If payload is a dict with 'text' key
                            if isinstance(payload, dict) and "text" in payload:
                                text_out = payload.get("text")
                            elif isinstance(payload, str):
                                text_out = payload
                            else:
                                text_out = str(payload)

                            logger.info("User command text: %s", text_out)
                            if self.speak_response:
                                self._speak_text(text_out)

                except KeyboardInterrupt:
                    logger.info("Interrupted by user; exiting")
                    break
                except Exception as e:
                    logger.error("Listener error: %s", e, exc_info=True)
                    time.sleep(0.5)


def main():
    parser = argparse.ArgumentParser(description="AK OS wake-word listener")
    parser.add_argument("--wake", nargs="+", default=["hey akos"], help="Wake words to listen for")
    parser.add_argument("--url", default="http://127.0.0.1:7002", help="AK OS backend URL")
    parser.add_argument("--speak", action="store_true", help="Speak recognized text via server TTS")
    parser.add_argument("--timeout", type=int, default=0, help="Timeout in seconds for listener (0 = forever)")
    args = parser.parse_args()

    listener = WakeListener(wake_words=args.wake, server_url=args.url, speak_response=args.speak, timeout=(args.timeout or None))
    listener.listen_forever()


if __name__ == "__main__":
    main()
