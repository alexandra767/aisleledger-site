import json, os, sys, unittest
sys.path.insert(0, os.path.dirname(__file__))
HELP = os.environ.get("HELP_JSON", os.path.expanduser("~/CodingProjects/aisleledger/shared/help/help.json"))


class BuildSupportTests(unittest.TestCase):
    def setUp(self):
        import build_support
        self.help = json.load(open(HELP))
        self.html = build_support.render(self.help)

    def test_every_faq_and_feature_title_appears(self):
        import html
        for item in self.help["faq"]:
            self.assertIn(html.escape(item["q"]), self.html)
        for item in self.help["features"]:
            self.assertIn(html.escape(item["title"]), self.html)

    def test_both_platform_cancel_steps_appear(self):
        self.assertIn("Play Store", self.html)
        self.assertIn("tap your name", self.html)
        self.assertIn("iPhone", self.html)
        self.assertIn("Android", self.html)

    def test_contact_email_present(self):
        self.assertIn("mailto:support@gigledger.org", self.html)

    def test_support_page_is_not_stale(self):
        """support.html must be exactly what help.json renders to — rerun scripts/build_support.py otherwise."""
        import build_support
        page = open(os.path.join(build_support.SITE_DIR, "support.html")).read()
        self.assertEqual(page, self.html, "support.html is stale: python3 scripts/build_support.py")

    def test_help_has_search_box(self):
        self.assertIn('<input type="search" id="help-search"', self.html)
        self.assertIn('<label for="help-search"', self.html)

    def test_help_lists_every_faq_without_js(self):
        import html, re
        for item in self.help["faq"]:
            self.assertIn(html.escape(item["q"]), self.html)
        self.assertNotRegex(self.html, r'class="help-item"[^>]*\bhidden\b')

    def test_help_search_has_empty_state(self):
        self.assertRegex(self.html, r'<p id="help-empty" class="help-empty" hidden>No answers match')

    def test_quick_start_steps_keep_their_numbers_when_filtered(self):
        for n in range(1, len(self.help["quickStart"]) + 1):
            self.assertIn(f'<li class="help-item" value="{n}">', self.html)

    def test_help_uses_site_layout(self):
        import layout
        self.assertIn('<link rel="stylesheet" href="site.css">', self.html)
        self.assertIn(layout.header("support.html"), self.html)
        self.assertIn(layout.footer(), self.html)

    def test_html_escapes(self):
        import build_support
        page = build_support.render({**self.help, "faq": [{"q": "Tom & Jerry <b>", "a": "x"}]})
        self.assertIn("Tom &amp; Jerry &lt;b&gt;", page)


if __name__ == "__main__":
    unittest.main()
