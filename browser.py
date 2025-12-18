from playwright.sync_api import sync_playwright
import json
import os

class Browser:
    def __init__(self, cookies_path=None, headless=False):
        self.cookies_path = cookies_path
        self.headless = headless
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None

    def start(self):
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=self.headless)
        self.context = self.browser.new_context()
        if self.cookies_path:
            self._load_cookies()
        self.page = self.context.new_page()
        return self.page

    def _load_cookies(self):
        path = os.path.abspath(self.cookies_path)
        if not os.path.exists(path):
            raise FileNotFoundError(f"No existe el archivo de cookies: {path}")

        with open(path, "r", encoding="utf-8") as f:
            cookies = json.load(f).get("cookies", [])
            self.context.add_cookies(cookies)
            
    def close(self):
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()