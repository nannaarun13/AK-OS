from automation.browser_control import *
from automation.desktop_control import *

from core.brain import think
from core.logger import log_agent
from core.security import is_safe

def process_command(command):

```
if not command:
    return "No command received."

command = command.strip()

log_agent(
    "Router",
    f"Received command: {command}"
)

if not is_safe(command):
    return "Blocked by AK OS security system."

lower = command.lower()

# --------------------------
# Browser Commands
# --------------------------

if "open youtube" in lower:

    open_website("https://youtube.com")

    return "Opening YouTube"

if "open google" in lower:

    open_website("https://google.com")

    return "Opening Google"

if "open chatgpt" in lower:

    open_website("https://chat.openai.com")

    return "Opening ChatGPT"

if "search google" in lower:

    query = lower.replace(
        "search google",
        ""
    ).strip()

    google_search(query)

    return f"Searching Google for {query}"

# --------------------------
# Desktop Commands
# --------------------------

if "take screenshot" in lower:

    screenshot()

    return "Screenshot taken"

if "show desktop" in lower:

    show_desktop()

    return "Showing desktop"

if "lock computer" in lower:

    lock_computer()

    return "Locking computer"

# --------------------------
# Project Commands
# --------------------------

if "scan project" in lower:

    return {
        "action": "scan_project"
    }

if "analyze project" in lower:

    return {
        "action": "analyze_project"
    }

if "repair project" in lower:

    return {
        "action": "repair_project"
    }

# --------------------------
# Voice Commands
# --------------------------

if "start listening" in lower:

    return {
        "action": "voice_start"
    }

if "stop listening" in lower:

    return {
        "action": "voice_stop"
    }

# --------------------------
# AI Brain Fallback
# --------------------------

return think(command)
```
