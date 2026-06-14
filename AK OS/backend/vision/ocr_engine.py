try:
    import pyautogui
    import pytesseract
except Exception:
    pyautogui = None
    pytesseract = None


def read_screen():
    if pyautogui is None or pytesseract is None:
        return {
            "status": "unavailable",
            "error": "pyautogui or pytesseract is not installed"
        }

    image = pyautogui.screenshot()
    return pytesseract.image_to_string(image)
