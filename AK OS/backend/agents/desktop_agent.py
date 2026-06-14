from automation.desktop_control import (

    write_text,
    screenshot,
    open_start,
    press_key

)


class DesktopAgent:

    def __init__(self):

        self.name = "Desktop Agent"

    def execute(

        self,
        task

    ):

        lower = task.lower()

        if lower.startswith("type "):

            text = lower.replace(

                "type ",
                ""

            )

            return write_text(text)

        if "screenshot" in lower:

            return screenshot()

        if "start menu" in lower:

            return open_start()

        if lower.startswith("press "):

            key = lower.replace(

                "press ",
                ""

            )

            return press_key(key)

        return "Unknown desktop task"


from core.lazy import LazyProxy

# Backward-compatible lazy desktop agent
desktop_agent = LazyProxy(DesktopAgent)