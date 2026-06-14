import os
import time
import traceback
from pathlib import Path

try:
    import pyautogui
except Exception:
    pyautogui = None

try:
    import pyperclip
except Exception:
    pyperclip = None


SCREENSHOT_DIR = Path(__file__).resolve().parent.parent / "screenshots"
SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)

if pyautogui is not None:
    pyautogui.FAILSAFE = False


def _desktop_unavailable():
    return "Desktop automation unavailable: pyautogui is not installed or no GUI session is available"


def screen_size():
    try:
        if pyautogui is None:
            return _desktop_unavailable()
        width, height = pyautogui.size()
        return {"width": width, "height": height}
    except Exception as exc:
        return str(exc)


def move_mouse(x, y, duration=0.3):
    try:
        if pyautogui is None:
            return _desktop_unavailable()
        pyautogui.moveTo(x, y, duration=duration)
        return f"Mouse moved to ({x}, {y})"
    except Exception as exc:
        traceback.print_exc()
        return str(exc)


def click(x=None, y=None):
    try:
        if pyautogui is None:
            return _desktop_unavailable()
        pyautogui.click(x=x, y=y)
        return "Mouse clicked"
    except Exception as exc:
        traceback.print_exc()
        return str(exc)


def double_click(x=None, y=None):
    try:
        if pyautogui is None:
            return _desktop_unavailable()
        pyautogui.doubleClick(x=x, y=y)
        return "Double click completed"
    except Exception as exc:
        traceback.print_exc()
        return str(exc)


def right_click(x=None, y=None):
    try:
        if pyautogui is None:
            return _desktop_unavailable()
        pyautogui.rightClick(x=x, y=y)
        return "Right click completed"
    except Exception as exc:
        traceback.print_exc()
        return str(exc)


def drag_mouse(x, y, duration=1):
    try:
        if pyautogui is None:
            return _desktop_unavailable()
        pyautogui.dragTo(x, y, duration=duration)
        return f"Dragged mouse to ({x}, {y})"
    except Exception as exc:
        traceback.print_exc()
        return str(exc)


def scroll(amount):
    try:
        if pyautogui is None:
            return _desktop_unavailable()
        pyautogui.scroll(amount)
        return f"Scrolled {amount}"
    except Exception as exc:
        traceback.print_exc()
        return str(exc)


def write_text(text, interval=0.02):
    try:
        if pyautogui is None:
            return _desktop_unavailable()
        pyautogui.write(str(text), interval=interval)
        return f"Typed text:\n{text}"
    except Exception as exc:
        traceback.print_exc()
        return str(exc)


def press_key(key):
    try:
        if pyautogui is None:
            return _desktop_unavailable()
        pyautogui.press(key)
        return f"Pressed key:\n{key}"
    except Exception as exc:
        traceback.print_exc()
        return str(exc)


def hotkey(*keys):
    try:
        if pyautogui is None:
            return _desktop_unavailable()
        pyautogui.hotkey(*keys)
        return f"Pressed hotkey:\n{keys}"
    except Exception as exc:
        traceback.print_exc()
        return str(exc)


def open_start():
    return press_key("win")


def open_run():
    return hotkey("win", "r")


def copy_text(text):
    try:
        if pyperclip is None:
            return "Clipboard automation unavailable: pyperclip is not installed"
        pyperclip.copy(str(text))
        return "Text copied"
    except Exception as exc:
        traceback.print_exc()
        return str(exc)


def paste():
    return hotkey("ctrl", "v")


def screenshot():
    try:
        if pyautogui is None:
            return _desktop_unavailable()
        filename = SCREENSHOT_DIR / f"screen_{int(time.time())}.png"
        image = pyautogui.screenshot()
        image.save(filename)
        return f"Screenshot saved:\n{filename}"
    except Exception as exc:
        traceback.print_exc()
        return str(exc)


def mouse_position():
    try:
        if pyautogui is None:
            return _desktop_unavailable()
        x, y = pyautogui.position()
        return {"x": x, "y": y}
    except Exception as exc:
        return str(exc)


def wait(seconds):
    try:
        time.sleep(float(seconds))
        return f"Waited {seconds} seconds"
    except Exception as exc:
        return str(exc)


def desktop_status():
    try:
        if pyautogui is None:
            return {"desktop": "offline", "reason": _desktop_unavailable()}
        width, height = pyautogui.size()
        mouse_x, mouse_y = pyautogui.position()
        return {
            "desktop": "online",
            "resolution": {"width": width, "height": height},
            "mouse": {"x": mouse_x, "y": mouse_y},
        }
    except Exception as exc:
        return {"desktop": "offline", "reason": str(exc)}


if __name__ == "__main__":
    print(desktop_status())
    print(screen_size())
    print(mouse_position())
