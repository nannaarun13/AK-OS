import time
import traceback
import logging

try:
    from voice.voice_router import VoiceRouter
    from voice.text_to_speech import speak_async, speak
except ImportError:
    from voice_router import VoiceRouter
    from text_to_speech import speak_async, speak

class MainVoiceLoop:
    def __init__(self):
        self.logger = logging.getLogger("AKOS.MainVoiceLoop")
        self.router = VoiceRouter()
        self.running = False

    def startup(self):
        print(
            "\n"
            "=====================\n"
            "AK OS VOICE SUBSYSTEM\n"
            "=====================\n"
        )
        speak_async("Voice loop initialized.")

    def run(self):
        self.startup()
        self.running = True

        try:
            # The start() method inside VoiceRouter handles the infinite loop and thread safety natively now.
            # We simply invoke it here.
            result = self.router.start()
            
            if isinstance(result, str) and "unavailable" in result.lower():
                self.logger.error(result)
                self.running = False
                
        except KeyboardInterrupt:
            self.logger.info("AK OS Voice Loop stopped manually.")
            self.running = False
            
        except Exception as e:
            self.logger.error(f"Critical Voice Loop Error: {e}")
            traceback.print_exc()
            time.sleep(2)
        finally:
            self.stop()

    def stop(self):
        self.running = False
        self.router.stop()

if __name__ == "__main__":
    loop = MainVoiceLoop()
    loop.run()