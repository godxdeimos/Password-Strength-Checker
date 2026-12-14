"""Real Chromium smoke tests against a temporary local Flask server."""
import json
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright, expect
from werkzeug.serving import make_server
from app import create_app


class BrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.db = Path(cls.tmp.name) / "test.db"
        app = create_app({"TESTING": True, "DATABASE": str(cls.db)})
        cls.server = make_server("127.0.0.1", 0, app)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.addClassCleanup(cls.server.server_close)
        cls.addClassCleanup(cls.server.shutdown)
        cls.url = f"http://127.0.0.1:{cls.server.server_port}"
        cls.pw = sync_playwright().start()
        cls.addClassCleanup(cls.pw.stop)
        cls.browser = cls.pw.chromium.launch()
        cls.addClassCleanup(cls.browser.close)

    def test_analyzer_history_and_privacy(self):
        page = self.browser.new_page(viewport={"width": 1280, "height": 900})
        self.addCleanup(page.close)
        errors, posts, requests = [], [], []
        page.on("pageerror", lambda error: errors.append(str(error)))
        def observe(req):
            requests.append(req.url)
            if req.method == "POST":
                posts.append((req.url, req.post_data))
        page.on("request", observe)
        response = page.goto(self.url)
        self.assertEqual(response.status, 200)
        self.assertIn("frame-ancestors 'none'", response.headers["content-security-policy"])
        expect(page.locator("#status")).to_have_text("Enter a sample password.")
        field = page.locator("#password")
        sample = "gV8!hZ2#sL7@wK6?"
        field.fill(sample)
        expect(page.locator("#strength")).to_have_text("Strong")
        self.assertEqual(posts, [])
        page.locator("#toggle").click()
        expect(field).to_have_attribute("type", "text")
        page.locator("#toggle").click()
        expect(field).to_have_attribute("type", "password")
        page.locator("#analyze").click()
        expect(page.locator("#save-status")).to_contain_text("saved to history")
        self.assertEqual(len(posts), 1)
        self.assertEqual(json.loads(posts[0][1]), {"strength": "Strong"})
        self.assertEqual(urlsplit(posts[0][0]).path, "/history")
        page.locator("#generate").click()
        self.assertEqual(len(field.input_value()), 24)
        page.locator("#clear").click()
        expect(field).to_have_value("")
        page.locator("#analyze").click()
        self.assertEqual(len(posts), 1)
        page.goto(self.url + "/history")
        expect(page.locator('[data-category="Strong"] strong')).to_have_text("1")
        page.reload()
        expect(page.locator('[data-category="Strong"] strong')).to_have_text("1")
        for route in ("/about", "/settings"):
            self.assertEqual(page.goto(self.url + route).status, 200)
        self.assertTrue(all(url.startswith(self.url + "/") for url in requests))
        self.assertNotIn(sample.encode(), self.db.read_bytes())
        self.assertEqual(errors, [])

    def test_responsive_layout_and_styles(self):
        for width in (375, 768, 1280):
            with self.subTest(width=width):
                page = self.browser.new_page(viewport={"width": width, "height": 900})
                try:
                    page.goto(self.url)
                    expect(page.locator("#password")).to_be_visible()
                    expect(page.locator("#analyze")).to_be_visible()
                    self.assertEqual(page.locator("body").evaluate("(el) => getComputedStyle(el).backgroundColor"), "rgb(244, 248, 245)")
                    self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
                finally:
                    page.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
