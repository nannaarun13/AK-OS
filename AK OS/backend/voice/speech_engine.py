import logging

# Act as a forwarder to the newly engineered, thread-safe TTS Engine
try:
    from voice.text_to_speech import speak as new_speak
    from voice.text_to_speech import speak_async as new_speak_async
except ImportError:
    from text_to_speech import speak as new_speak
    from text_to_speech import speak_async as new_speak_async

logger = logging.getLogger("AKOS.SpeechEngine_LegacyAdapter")

def _get_engine():
    logger.warning("Legacy _get_engine called. Use text_to_speech.py directly for direct engine manipulation.")
    return None

def speak(text):
    if not text:
        return
    logger.debug("Forwarding legacy speak call to new TTS architecture.")
    new_speak(text)

def speak_async(text):
    if not text:
        return
    new_speak_async(text)