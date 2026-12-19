import unittest
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]

class BrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(ROOT)))
        cls.thread = Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = f"http://127.0.0.1:{cls.server.server_port}/"
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def test_responsive_assets_and_navigation(self):
        for width in (390, 768, 1024, 1440):
            with self.subTest(width=width):
                page = self.browser.new_page(viewport={"width": width, "height": 900}, reduced_motion="reduce")
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                try:
                    response = page.goto(self.url)
                    self.assertEqual(response.status, 200)
                    self.assertTrue(page.locator("h1").is_visible())
                    self.assertTrue(page.evaluate("Array.from(document.images).every(i => i.complete && i.naturalWidth > 0)"))
                    self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"))
                    page.keyboard.press("Tab")
                    self.assertEqual(page.evaluate("document.activeElement.className"), "skip")
                    page.keyboard.press("Enter")
                    self.assertTrue(page.url.endswith("#main"))
                    page.locator('nav a[href="#resources"]').click()
                    self.assertTrue(page.url.endswith("#resources"))
                    page.locator('details summary').first.click()
                    self.assertTrue(page.locator('details').first.get_attribute("open") is not None)
                    self.assertEqual(errors, [])
                finally:
                    page.close()

    def test_educational_guides(self):
        page = self.browser.new_page(viewport={"width":390,"height":844}, reduced_motion="reduce")
        try:
            page.goto(self.url)
            page.get_by_role("link", name="Read the planning guide").click()
            self.assertTrue(page.url.endswith("guides.html#planning"))
            self.assertTrue(page.locator("#planning").is_visible())
            self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"))
            for section in ("strength", "progress"):
                page.locator(f'a[href="#{section}"]').click()
                self.assertTrue(page.url.endswith("#"+section))
            page.get_by_role("link", name="Return to homepage").click()
            self.assertEqual(page.url, self.url)
        finally:
            page.close()

    def test_service_pathways(self):
        page = self.browser.new_page(viewport={"width":390,"height":844}, reduced_motion="reduce")
        try:
            for section, label, goal in (
                ("strength", "strength", "Build strength"),
                ("fitness", "fitness", "Improve general fitness"),
                ("habits", "habits", "Build consistent habits"),
            ):
                page.goto(self.url)
                page.locator(f'a[href="training.html#{section}"]').click()
                self.assertTrue(page.locator("#"+section).is_visible())
                self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"))
                page.get_by_role("link", name=f"Prepare a {label} inquiry").click()
                self.assertEqual(page.locator("#goal").input_value(), goal)
                self.assertTrue(page.url.endswith("#start"))
            page.goto(self.url+"?goal=unknown#start")
            self.assertEqual(page.locator("#goal").input_value(), "")
        finally:
            page.close()

    def test_weekly_planner(self):
        page = self.browser.new_page(viewport={"width":390,"height":844}, reduced_motion="reduce")
        try:
            page.goto(self.url)
            page.get_by_role("link", name="Try the weekly training planner").click()
            self.assertTrue(page.url.endswith("planner.html"))
            self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"))
            page.get_by_role("button", name="Calculate weekly time").click()
            self.assertEqual(page.locator("#planner-result").inner_text(), "")
            page.locator("#sessions").select_option("3")
            page.locator("#minutes").select_option("45")
            page.get_by_role("button", name="Calculate weekly time").click()
            self.assertIn("135 minutes per week", page.locator("#planner-result").inner_text())
            self.assertIn("2 h 15 min", page.locator("#planner-result").inner_text())
            page.locator("#minutes").select_option("60")
            self.assertEqual(page.locator("#planner-result").inner_text(), "")
            page.get_by_role("button", name="Calculate weekly time").click()
            self.assertIn("180 minutes per week", page.locator("#planner-result").inner_text())
            page.get_by_role("button", name="Reset").click()
            self.assertEqual(page.locator("#planner-result").inner_text(), "")
            self.assertEqual(page.locator("#sessions").input_value(), "")
        finally:
            page.close()

    def test_alternate_brand(self):
        page = self.browser.new_page(accept_downloads=True)
        try:
            script = (ROOT / "assets/brand/identity.js").read_text()
            script = script.replace('"Mad Mallard Personal Training"', '"Example Fitness Studio"').replace('"MAD MALLARD"', '"EXAMPLE FITNESS"').replace('"mad-mallard"', '"example-fitness"').replace('"#102d24"', '"#142c4e"')
            page.route("**/assets/brand/identity.js", lambda route: route.fulfill(status=200, content_type="application/javascript", body=script))
            for path in ("", "training.html", "guides.html", "planner.html", "404.html"):
                page.goto(self.url+path)
                self.assertIn("Example Fitness Studio", page.title())
                self.assertIn("Example Fitness Studio", page.locator("[data-brand-name]").first.inner_text())
                self.assertEqual(page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--forest').trim()"), "#142c4e")
                self.assertNotIn("Mad Mallard Personal Training", page.locator("body").inner_text())
            page.goto(self.url)
            page.locator("#goal").select_option("Build strength")
            page.locator("#experience").select_option("Beginner")
            page.locator("#equipment").select_option("Gym access")
            page.locator("#schedule").select_option("1–2 days")
            page.get_by_role("button", name="Prepare inquiry").click()
            with page.expect_download() as download:
                page.get_by_role("button", name="Save inquiry").click()
            self.assertEqual(download.value.suggested_filename, "example-fitness-training-inquiry.txt")
            self.assertIn("Example Fitness Studio", Path(download.value.path()).read_text(encoding="utf-8"))
        finally:
            page.close()

    def test_consultation_workflow(self):
        page = self.browser.new_page(viewport={"width":390,"height":844}, accept_downloads=True, reduced_motion="reduce")
        try:
            page.goto(self.url)
            page.locator('[data-goal="Build strength"]').click()
            self.assertEqual(page.locator("#goal").input_value(), "Build strength")
            page.get_by_role("button", name="Prepare inquiry").click()
            self.assertFalse(page.locator("#download").is_visible())
            page.locator("#experience").select_option(label="Beginner")
            page.locator("#equipment").select_option(label="Gym access")
            page.locator("#schedule").select_option(label="1–2 days")
            page.get_by_role("button", name="Prepare inquiry").click()
            self.assertIn("Build strength", page.locator("#result").inner_text())
            with page.expect_download() as download:
                page.get_by_role("button", name="Save inquiry").click()
            self.assertIn("Build strength", Path(download.value.path()).read_text(encoding="utf-8"))
            page.locator("#schedule").select_option(label="3–4 days")
            self.assertFalse(page.locator("#download").is_visible())
            page.get_by_role("button", name="Prepare inquiry").click()
            page.get_by_role("button", name="Start over").click()
            self.assertEqual(page.locator("#goal").input_value(), "")
            self.assertFalse(page.locator("#download").is_visible())
        finally:
            page.close()

if __name__ == "__main__":
    unittest.main()
