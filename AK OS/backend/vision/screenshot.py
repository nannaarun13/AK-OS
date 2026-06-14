from pathlib import Path

try:
    import pyautogui
except Exception:
    pyautogui = None


def capture(path="screen.png"):
    if pyautogui is None:
        return {
            "status": "unavailable",
            "error": "pyautogui is not installed or no GUI session is available"
        }

    output_path = Path(path)
    image = pyautogui.screenshot()
    image.save(output_path)
    return str(output_path)
