try:
    import pyautogui
except Exception:
    pyautogui = None


def _unavailable():
    return "Desktop control unavailable: pyautogui is not installed or no GUI session is available"


def move_mouse_left():
    if pyautogui is None:
        return _unavailable()
    pyautogui.move(-200, 0)
    return "Mouse moved left"


def move_mouse_right():
    if pyautogui is None:
        return _unavailable()
    pyautogui.move(200, 0)
    return "Mouse moved right"


def click():
    if pyautogui is None:
        return _unavailable()
    pyautogui.click()
    return "Clicked"


def double_click():
    if pyautogui is None:
        return _unavailable()
    pyautogui.doubleClick()
    return "Double clicked"


def scroll_down():
    if pyautogui is None:
        return _unavailable()
    pyautogui.scroll(-500)
    return "Scrolled down"


def scroll_up():
    if pyautogui is None:
        return _unavailable()
    pyautogui.scroll(500)
    return "Scrolled up"
