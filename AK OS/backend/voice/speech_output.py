import logging

try:
    from voice.text_to_speech import speak, speak_async, stop_speaking
except ImportError:
    from text_to_speech import speak, speak_async, stop_speaking

logger = logging.getLogger("AKOS.SpeechOutput")

def say(text: str):
    """Legacy alias for speak."""
    logger.debug("Legacy speech_output.say() called.")
    speak(text)

def say_async(text: str):
    """Legacy alias for speak_async."""
    speak_async(text)

def silence():
    """Legacy alias for stop_speaking."""
    stop_speaking()