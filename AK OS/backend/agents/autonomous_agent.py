from core.brain import brain

from automation.browser_control import (
    open_website,
    google_search
)

from automation.desktop_control import (
    write_text,
    screenshot
)


class AutonomousAgent:

    def __init__(self):

        self.name = "AK Autonomous Agent"

    def execute(self, task):

        lower = task.lower()

        # =====================================
        # BROWSER
        # =====================================

        if lower.startswith("open "):

            target = lower.replace(

                "open ",
                ""

            )

            return open_website(target)

        # =====================================
        # SEARCH
        # =====================================

        if lower.startswith("search "):

            target = lower.replace(

                "search ",
                ""

            )

            return google_search(target)

        # =====================================
        # TYPE
        # =====================================

        if lower.startswith("type "):

            text = lower.replace(

                "type ",
                ""

            )

            return write_text(text)

        # =====================================
        # SCREENSHOT
        # =====================================

        if "screenshot" in lower:

            return screenshot()

        # =====================================
        # AI
        # =====================================

        return brain.think(task)


from core.lazy import LazyProxy

# Backward-compatible lazy agent
agent = LazyProxy(AutonomousAgent)
