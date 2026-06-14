def run_test():
    try:
        import speech_recognition as sr
    except Exception as exc:
        return f"Microphone test unavailable: {exc}"

    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("Speak now")
        audio = recognizer.listen(source)
        return recognizer.recognize_google(audio)


if __name__ == "__main__":
    print(run_test())
