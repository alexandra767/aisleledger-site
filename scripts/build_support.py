"""Writes support.html from the apps' shared help text, so the website says
exactly what the iPhone and Android apps say.

python3 scripts/build_support.py [path/to/help.json]   (default: the app repo's shared/help/help.json)
"""
import html, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import layout  # noqa: E402

PLATFORM = {"ios": "iPhone", "android": "Android"}


def e(s):
    return html.escape(s, quote=True)


def label(item):
    p = item.get("platform")
    return f" (on {PLATFORM[p]})" if p else ""


SEARCH_JS = """<script>
(function () {
  var box = document.getElementById("help-search");
  var empty = document.getElementById("help-empty");
  var items = Array.prototype.slice.call(document.querySelectorAll(".help-item"));
  var sections = Array.prototype.slice.call(document.querySelectorAll(".help-section"));
  box.addEventListener("input", function () {
    var words = box.value.toLowerCase().split(/\\s+/).filter(Boolean);
    var shown = 0;
    items.forEach(function (el) {
      var text = el.textContent.toLowerCase();
      var match = words.every(function (w) { return text.indexOf(w) !== -1; });
      el.hidden = !match;
      if (match) shown++;
    });
    sections.forEach(function (sec) {
      sec.hidden = !sec.querySelector(".help-item:not([hidden])");
    });
    empty.hidden = shown > 0;
  });
})();
</script>
"""


def section(title, items):
    return [f'<section class="help-section"><h2>{e(title)}</h2>'] + items + ["</section>"]


def render(help):
    c = help["contact"]
    mail = f'mailto:{e(c["email"])}?subject={e(c["subject"]).replace(" ", "%20")}'
    out = [layout.head("AisleLedger — Help", "Help and contact for AisleLedger on iPhone and Android."),
           layout.header("support.html"),
           '<main id="main" class="wrap">',
           "<h1>Help</h1>",
           f'<p>Email <a href="{mail}">{e(c["email"])}</a>. '
           f'Put "AisleLedger" in the subject so we can find it fast. {e(c["note"])}</p>',
           '<p class="meta">The same help is in the app: Settings → Help &amp; Support (iPhone and Android).</p>',
           '<div class="help-search"><label for="help-search">Search help</label><br>'
           '<input type="search" id="help-search" placeholder="Try tax, receipt or bananas" autocomplete="off"></div>',
           f'<p id="help-empty" class="help-empty" hidden>No answers match. Try another word, or email '
           f'<a href="{mail}">{e(c["email"])}</a>.</p>']
    out += section("Quick start", ['<ol class="quick-start">'] + [
        f'<li class="help-item" value="{n}"><strong>{e(s["title"])}.</strong> {e(s["detail"])}</li>'
        for n, s in enumerate(help["quickStart"], 1)] + ["</ol>"])
    out += section("How it works", [
        f'<div class="help-item"><h3>{e(f["title"])}</h3><p>{e(f["body"])}</p></div>' for f in help["features"]])
    out += section("Subscription", [
        f'<div class="help-item"><h3>{e(s["title"])}{e(label(s))}</h3><p>{e(s["detail"])}</p></div>' for s in help["subscription"]])
    out += section("Questions", [
        f'<div class="help-item"><h3>{e(q["q"])}{e(label(q))}</h3><p>{e(q["a"])}</p></div>' for q in help["faq"]])
    out += ["<h2>Links</h2>", "<ul>"]
    out += [f'<li><a href="{e(l["url"])}">{e(l["title"])}</a></li>' for l in help["links"]]
    out += ["</ul>", "</main>", layout.footer(), SEARCH_JS + "</body>", "</html>", ""]
    return "\n".join(out)


DEFAULT_HELP = os.path.expanduser("~/CodingProjects/aisleledger/shared/help/help.json")
SITE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("HELP_JSON", DEFAULT_HELP)
    dest = os.path.join(SITE_DIR, "support.html")
    open(dest, "w").write(render(json.load(open(src))))
    print("wrote", dest)
