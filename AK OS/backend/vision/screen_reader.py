try:
    import numpy as np
    import pyautogui
    import pytesseract
except Exception:
    np = None
    pyautogui = None
    pytesseract = None

try:
    import cv2  # noqa: F401
except Exception:
    cv2 = None


def read_screen():
    if np is None or pyautogui is None or pytesseract is None:
        return {
            "status": "unavailable",
            "error": "screen reader dependencies are not installed"
        }

    screenshot = pyautogui.screenshot()
    frame = np.array(screenshot)
    return pytesseract.image_to_string(frame)
