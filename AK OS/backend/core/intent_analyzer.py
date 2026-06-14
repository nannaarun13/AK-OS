def detect_intent(text):

    text = text.lower()

    if any(x in text for x in [
        "search",
        "open website",
        "google"
    ]):
        return "browser"

    if any(x in text for x in [
        "remember",
        "recall",
        "memory"
    ]):
        return "memory"

    if any(x in text for x in [
        "write code",
        "python",
        "program"
    ]):
        return "coding"

    return "general"