import urllib.parse
import webbrowser

try:
    from playwright.sync_api import sync_playwright
except Exception:
    sync_playwright = None


def play_video(query):
    search_url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote(str(query or ""))

    if sync_playwright is None:
        webbrowser.open(search_url)
        return "Playwright unavailable; opened YouTube search in default browser."

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        page.goto(search_url)
        page.click("ytd-video-renderer")
        return "YouTube video opened."
