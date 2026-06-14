class WakeWordDetector:

    def __init__(self):

        self.wake_words = [

            "ak os",
            "akos",
            "a k os",

            "hey ak os",
            "hello ak os",

            "hey akos",
            "hello akos"
        ]

    def detected(
        self,
        text
    ):

        if not text:
            return False

        text = text.lower()

        for wake in self.wake_words:

            if wake in text:
                return True

        return False

    def remove_wake_word(
        self,
        text
    ):

        text = text.lower()

        for wake in self.wake_words:

            text = text.replace(
                wake,
                ""
            )

        return text.strip()


try:
    from core.lazy import LazyProxy

    wake_detector = LazyProxy(WakeWordDetector)
except Exception:
    wake_detector = WakeWordDetector()