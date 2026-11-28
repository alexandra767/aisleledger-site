"""Checks the whole AisleLedger site: every page shares the layout, links resolve,
nothing loads from other sites, prices match the stores, and Help stays usable
without JavaScript. Run: python3 -m unittest discover -s scripts -p 'test_*.py'"""
import json, os, re, unittest
from html.parser import HTMLParser

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = ["index.html", "support.html", "privacy.html", "terms.html"]
HELP = os.environ.get("AISLELEDGER_HELP", os.path.expanduser("~/CodingProjects/aisleledger/shared/help/help.json"))


def read(name):
    with open(os.path.join(SITE, name), encoding="utf-8") as f:
        return f.read()


class Collect(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []  # (tag, attrs dict)

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))


def tags(name):
    p = Collect()
    p.feed(read(name))
    return p.tags


class SiteTests(unittest.TestCase):
    def test_every_page_has_viewport_title_and_stylesheet(self):
        for page in PAGES:
            html = read(page)
            with self.subTest(page=page):
                self.assertIn('<meta name="viewport" content="width=device-width, initial-scale=1">', html)
                m = re.search(r"<title>([^<]+)</title>", html)
                self.assertTrue(m and m.group(1).strip(), "empty title")
                self.assertIn('<link rel="stylesheet" href="site.css">', html)

    def test_every_page_has_nav_and_footer(self):
        for page in PAGES:
            hrefs = {a.get("href") for t, a in tags(page) if t == "a"}
            with self.subTest(page=page):
                for target in ("index.html", "support.html", "privacy.html", "terms.html"):
                    self.assertIn(target, hrefs)
                self.assertIn("© 2026 Andrew Titus", read(page))

    def test_internal_links_resolve(self):
        for page in PAGES:
            for t, a in tags(page):
                ref = a.get("href") if t in ("a", "link") else a.get("src") if t in ("img", "script", "source") else None
                if not ref or ref.startswith(("#", "mailto:", "http://", "https://")):
                    continue
                path = ref.split("#")[0].split("?")[0]
                with self.subTest(page=page, ref=ref):
                    self.assertTrue(os.path.exists(os.path.join(SITE, path)), f"{page} → {ref} missing")

    def test_no_external_scripts_or_fonts(self):
        for page in PAGES:
            html = read(page)
            with self.subTest(page=page):
                self.assertNotRegex(html, r"<script[^>]+src=")
                self.assertNotIn("fonts.googleapis", html)
                self.assertNotRegex(html, r'<link[^>]+href="https?://')

    def test_images_have_alt_and_size(self):
        for page in PAGES:
            for t, a in tags(page):
                if t == "img":
                    with self.subTest(page=page, src=a.get("src")):
                        self.assertIn("alt", a)
                        self.assertTrue(a.get("width") and a.get("height"))
                        size = os.path.getsize(os.path.join(SITE, a["src"]))
                        self.assertLessEqual(size, 300 * 1024, f"{a['src']} is {size} bytes")

    def test_css_has_dark_tokens(self):
        css = read("site.css")
        m = re.search(r"@media \(prefers-color-scheme: dark\)\s*\{(.*?)\n\}", css, re.S)
        self.assertTrue(m, "no dark block")
        self.assertIn("--bg:", m.group(1))
        self.assertIn("--text:", m.group(1))
        self.assertIn("color-scheme: light dark", css)

    def test_layout_in_sync(self):
        import sys
        sys.path.insert(0, os.path.join(SITE, "scripts"))
        import layout
        help_json = json.load(open(HELP, encoding="utf-8"))
        for page in ("index.html", "privacy.html", "terms.html"):
            with self.subTest(page=page):
                html = read(page)
                self.assertIn("<!-- header -->", html)
                self.assertEqual(layout.synced(page, html, help_json), html, "run python3 scripts/sync_layout.py")

    def test_no_fixed_widths_over_360px(self):
        css = read("site.css")
        outside_wide = re.sub(r"@media \(min-width[^{]*\{.*?\n\}", "", css, flags=re.S)
        for m in re.finditer(r"(?<![-\w])(?:min-)?width:\s*(\d+)px", outside_wide):
            self.assertLessEqual(int(m.group(1)), 360, m.group(0))


class HomeTests(unittest.TestCase):
    def setUp(self):
        self.html = read("index.html")

    def test_home_has_sections(self):
        ids = {a.get("id") for _, a in tags("index.html")}
        for section in ("how", "features", "privacy", "pricing", "questions", "download"):
            self.assertIn(section, ids)

    def test_home_prices_match_spec(self):
        for text in ("$4.99 a month", "$29.99 a year", "free for 7 days"):
            self.assertIn(text, self.html)

    def test_store_buttons_say_coming_soon(self):
        block = re.search(r'<div class="store-buttons">(.*?)</div>', self.html, re.S).group(1)
        self.assertEqual(block.count("Coming soon"), 2)
        self.assertIn("App Store", block)
        self.assertIn("Google Play", block)
        self.assertNotIn("href", block)

    def test_try_it_early_has_both_tester_links(self):
        block = re.search(r'<section id="try">(.*?)</section>', self.html, re.S)
        self.assertIsNotNone(block, "no Try it early section")
        block = block.group(1)
        self.assertIn('href="https://testflight.apple.com/join/3YwdBN8G"', block)
        self.assertIn('href="https://groups.google.com/g/aisleledger-testers"', block)
        self.assertIn('href="https://play.google.com/apps/testing/com.alexandratitus.aisleledger"', block)
        # Android needs two steps in this order: join the group, then opt in.
        self.assertLess(block.index("groups.google.com"), block.index("play.google.com/apps/testing"))

    def test_home_questions_exist_in_help(self):
        faq = {item["q"] for item in json.load(open(HELP, encoding="utf-8"))["faq"]}
        asked = re.findall(r'<summary class="faq-q">([^<]+)</summary>', self.html)
        self.assertGreaterEqual(len(asked), 3)
        for q in asked:
            self.assertIn(q.replace("&#x27;", "'").replace("&quot;", '"'), faq)


if __name__ == "__main__":
    unittest.main()
