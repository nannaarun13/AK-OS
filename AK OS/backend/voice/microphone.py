try:
    import speech_recognition as sr
except Exception:
    sr = None


class MicrophoneListener:

    def __init__(self):

        self.recognizer = sr.Recognizer() if sr else None

        if not self.recognizer:

            return

        self.recognizer.energy_threshold = 300

        self.recognizer.dynamic_energy_threshold = True

        self.recognizer.pause_threshold = 0.8

        self.recognizer.non_speaking_duration = 0.5

    # ==================================
    # LISTEN
    # ==================================

    def listen(
        self,
        timeout=10,
        phrase_time_limit=10
    ):

        try:

            if sr is None or self.recognizer is None:

                print(
                    "[AK OS] Speech recognition is not installed."
                )

                return ""

            with sr.Microphone() as source:

                print(
                    "\n[AK OS] Listening..."
                )

                self.recognizer.adjust_for_ambient_noise(
                    source,
                    duration=1
                )

                print(
                    "[AK OS] Speak now..."
                )

                audio = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=phrase_time_limit
                )

                try:

                    text = (
                        self.recognizer
                        .recognize_google(
                            audio
                        )
                    )

                    print(
                        f"[USER] {text}"
                    )

                    return text

                except sr.UnknownValueError:

                    print(
                        "[AK OS] Could not understand audio."
                    )

                    return ""

                except sr.RequestError as e:

                    print(
                        f"[AK OS] Speech service error: {e}"
                    )

                    return ""

        except sr.WaitTimeoutError:

            print(
                "[AK OS] Listening timeout."
            )

            return ""

        except Exception as e:

            print(
                f"[AK OS] Microphone Error: {e}"
            )

            return ""

    # ==================================
    # TEST MICROPHONE
    # ==================================

    def test_microphone(self):

        try:

            if sr is None:

                return []

            devices = (
                sr.Microphone
                .list_microphone_names()
            )

            print(
                "\nDetected Microphones:\n"
            )

            for i, device in enumerate(
                devices
            ):

                print(
                    f"{i}: {device}"
                )

            return devices

        except Exception as e:

            print(
                f"Microphone Test Error: {e}"
            )

            return []

    # ==================================
    # HEALTH
    # ==================================

    def health(self):

        try:

            if sr is None:

                return {

                    "status":
                    "offline",

                    "reason":
                    "speech_recognition is not installed",

                    "devices":
                    0
                }

            devices = (
                sr.Microphone
                .list_microphone_names()
            )

            return {

                "status":
                "online",

                "devices":
                len(devices),

                "microphones":
                devices
            }

        except Exception:

            return {

                "status":
                "offline",

                "devices":
                0
            }


# ==================================
# GLOBAL INSTANCE
# ==================================

try:
    from core.lazy import LazyProxy

    microphone = LazyProxy(MicrophoneListener)
except Exception:
    microphone = MicrophoneListener()


# ==================================
# COMPATIBILITY
# ==================================

def listen():

    return microphone.listen()


# ==================================
# TEST
# ==================================

if __name__ == "__main__":

    microphone.test_microphone()

    while True:

        text = listen()

        if text:

            print(
                f"\nRECOGNIZED: {text}\n"
            )
