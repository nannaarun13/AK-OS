
import threading
import time
import signal
import sys

from voice.main_voice_loop import MainVoiceLoop


class AKOS:

    def __init__(self):

        self.running = True

        self.voice_loop = MainVoiceLoop()

        self.voice_thread = None

    def startup_message(self):

        print("\n")
        print("=" * 50)
        print("AK OS INITIALIZING...")
        print("=" * 50)
        print()

    def start_voice_system(self):

        try:

            self.voice_loop.run()

        except Exception as e:

            print(
                f"Voice System Error: {e}"
            )

    def start_threads(self):

        self.voice_thread = threading.Thread(
            target=self.start_voice_system,
            name="VoiceThread",
            daemon=True
        )

        self.voice_thread.start()

        print(
            "Voice Thread Started"
        )

    def keep_alive(self):

        while self.running:

            time.sleep(1)

    def shutdown(self):

        print(
            "\nShutting down AK OS..."
        )

        self.running = False

        try:

            self.voice_loop.stop()

        except:
            pass

        sys.exit(0)

    def start(self):

        self.startup_message()

        self.start_threads()

        self.keep_alive()


akos = AKOS()


def signal_handler(sig, frame):

    akos.shutdown()


signal.signal(
    signal.SIGINT,
    signal_handler
)

signal.signal(
    signal.SIGTERM,
    signal_handler
)


if __name__ == "__main__":

    akos.start()
