import time

try:
    import speech_recognition as sr
except Exception:
    sr = None

# =====================================
# SPEECH RECOGNIZER
# =====================================

recognizer = sr.Recognizer() if sr else None

if recognizer:

    recognizer.energy_threshold = 300

    recognizer.pause_threshold = 1.2

    recognizer.dynamic_energy_threshold = True

# =====================================
# SUPPORTED LANGUAGES
# =====================================

SUPPORTED_LANGUAGES = [
    "en-IN",
    "te-IN",
    "hi-IN"
]

# =====================================
# LISTEN FUNCTION
# =====================================

def listen():

    try:

        if sr is None or recognizer is None:

            print("\nSpeech recognition is not installed")

            return ""

        with sr.Microphone() as source:

            print("\n================================")
            print(" Listening...")
            print("================================")

            # Noise reduction
            recognizer.adjust_for_ambient_noise(
                source,
                duration=1
            )

            audio = recognizer.listen(
                source,
                timeout=10,
                phrase_time_limit=12
            )

            print("Processing voice...")

        # =================================
        # TRY ENGLISH
        # =================================

        try:

            text = recognizer.recognize_google(
                audio,
                language="en-IN"
            )

            print(f"\n[ENGLISH]: {text}")

            return text

        except:
            pass

        # =================================
        # TRY TELUGU
        # =================================

        try:

            text = recognizer.recognize_google(
                audio,
                language="te-IN"
            )

            print(f"\n[TELUGU]: {text}")

            return text

        except:
            pass

        # =================================
        # TRY HINDI
        # =================================

        try:

            text = recognizer.recognize_google(
                audio,
                language="hi-IN"
            )

            print(f"\n[HINDI]: {text}")

            return text

        except:
            pass

        return ""

    # =====================================
    # TIMEOUT
    # =====================================

    except sr.WaitTimeoutError:

        print("\nNo speech detected")

        return ""

    # =====================================
    # UNKNOWN AUDIO
    # =====================================

    except sr.UnknownValueError:

        print("\nCould not understand audio")

        return ""

    # =====================================
    # INTERNET ERROR
    # =====================================

    except sr.RequestError as e:

        print("\nSpeech API Error:", e)

        return ""

    # =====================================
    # GENERAL ERROR
    # =====================================

    except Exception as e:

        print("\nMic Error:", e)

        return ""

# =====================================
# TEST MODE
# =====================================

if __name__ == "__main__":

    print("\n================================")
    print(" AK SPEECH INPUT TEST ")
    print("================================")

    while True:

        text = listen()

        if text:

            print("\nYOU SAID:", text)

        time.sleep(1)
