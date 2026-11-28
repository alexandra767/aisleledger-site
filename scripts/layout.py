"""The header and footer every AisleLedger page shares.

Hand-written pages (index, privacy, terms) carry them between marker comments;
`python3 scripts/sync_layout.py` rewrites those regions. build_support.py uses them
directly. test_site.py fails if a page drifts from what is here."""
import html
import re

CONTACT = "support@gigledger.org"

NAV = [("index.html#how", "How it works"), ("index.html#pricing", "Pricing"),
       ("support.html", "Help"), ("privacy.html", "Privacy")]


def head(title, description, extra=""):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<meta name="robots" content="index,follow">
<link rel="icon" href="favicon.png">
<link rel="apple-touch-icon" href="img/icon-180.png">
<link rel="stylesheet" href="site.css">
{extra}</head>
<body>
"""


def header(current=""):
    links = "".join(
        f'<a href="{href}"' + (' aria-current="page"' if href == current else "") + f">{label}</a>"
        for href, label in NAV)
    return f"""<!-- header -->
<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><div class="wrap">
<a class="brand" href="index.html"><img src="img/icon-64.png" alt="" width="32" height="32">AisleLedger</a>
<nav class="site-nav" aria-label="Main">{links}</nav>
</div></header>
<!-- /header -->"""


def footer():
    return f"""<!-- footer -->
<footer class="site-footer"><div class="wrap">
<span>© 2026 Andrew Titus</span>
<nav aria-label="More"><a href="index.html">Home</a><a href="support.html">Help</a><a href="privacy.html">Privacy</a><a href="terms.html">Terms</a><a href="mailto:{CONTACT}">Contact</a></nav>
</div></footer>
<!-- /footer -->"""


CURRENT = {"index.html": "", "support.html": "support.html", "privacy.html": "privacy.html", "terms.html": ""}

# The home page's questions, answered with the app's own Help text (help.json).
HOME_QUESTIONS = [
    "How does the app know my tax rate?",
    "What order do I scan in?",
    "How do I add bananas or deli items?",
    "Are my receipt and coupon photos uploaded?",
]


def faq_block(help):
    answers = {item["q"]: item["a"] for item in help["faq"] if not item.get("platform")}
    rows = "".join(
        f'<details><summary class="faq-q">{html.escape(q)}</summary><p>{html.escape(answers[q])}</p></details>\n'
        for q in HOME_QUESTIONS)
    return f'<!-- faq -->\n<div class="faq">\n{rows}</div>\n<!-- /faq -->'


def synced(name, page, help=None):
    """`page` with its header, footer (and, given help.json, home questions) regions replaced by the current ones."""
    page = re.sub(r"<!-- header -->.*?<!-- /header -->", lambda m: header(CURRENT.get(name, "")), page, flags=re.S)
    page = re.sub(r"<!-- footer -->.*?<!-- /footer -->", lambda m: footer(), page, flags=re.S)
    if help is not None:
        page = re.sub(r"<!-- faq -->.*?<!-- /faq -->", lambda m: faq_block(help), page, flags=re.S)
    return page
