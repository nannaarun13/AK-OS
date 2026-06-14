import threading
import webbrowser
from urllib.parse import quote_plus

try:
    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service
    from webdriver_manager.chrome import ChromeDriverManager
except Exception:
    webdriver = None
    Service = None
    ChromeDriverManager = None


_driver = None
_driver_lock = threading.Lock()


def selenium_available() -> bool:
    return webdriver is not None and Service is not None and ChromeDriverManager is not None


def create_driver():
    if not selenium_available():
        raise RuntimeError("Selenium browser automation dependencies are not installed")

    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-extensions")
    options.add_argument("--remote-allow-origins=*")

    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options
    )
    driver.set_page_load_timeout(30)
    return driver


def ensure_driver():
    global _driver

    with _driver_lock:
        try:
            if _driver is None:
                _driver = create_driver()
            _driver.current_url
        except Exception:
            try:
                if _driver:
                    _driver.quit()
            except Exception:
                pass
            _driver = create_driver()

    return _driver


def normalize_url(url):
    url = str(url or "").strip()
    if not url:
        raise ValueError("Website name missing.")
    if not url.startswith(("http://", "https://")):
        url = f"https://{url}"
    return url


def _open_with_default_browser(url):
    webbrowser.open(url)
    return f"Opened {url}"


def open_website(url):
    try:
        target = normalize_url(url)

        if not selenium_available():
            return _open_with_default_browser(target)

        driver = ensure_driver()
        driver.get(target)
        return f"Opened {target}"
    except Exception as exc:
        return f"Open Website Error\n\n{exc}"


def google_search(query):
    try:
        query = str(query or "").strip()
        if not query:
            return "Search query missing."

        search_url = f"https://www.google.com/search?q={quote_plus(query)}"

        if not selenium_available():
            return _open_with_default_browser(search_url)

        driver = ensure_driver()
        driver.get(search_url)
        return f"Google search: {query}"
    except Exception as exc:
        return f"Google Search Error\n\n{exc}"


def open_google():
    return open_website("https://www.google.com")


def open_youtube():
    return open_website("https://www.youtube.com")


def get_current_url():
    try:
        if not selenium_available():
            return None
        driver = ensure_driver()
        return driver.current_url
    except Exception:
        return None


def refresh_page():
    try:
        if not selenium_available():
            return "Refresh unavailable: Selenium browser automation dependencies are not installed"
        driver = ensure_driver()
        driver.refresh()
        return "Page refreshed"
    except Exception as exc:
        return f"Refresh Error\n\n{exc}"


def close_browser():
    global _driver

    try:
        if _driver:
            _driver.quit()
    except Exception:
        pass

    _driver = None
    return "Browser closed"
