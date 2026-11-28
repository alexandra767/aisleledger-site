"""Rewrites the shared header/footer in the hand-written pages from scripts/layout.py.
python3 scripts/sync_layout.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import layout  # noqa: E402

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

for name in ("index.html", "privacy.html", "terms.html"):
    path = os.path.join(SITE, name)
    with open(path, encoding="utf-8") as f:
        page = f.read()
    new = layout.synced(name, page)
    if new != page:
        with open(path, "w", encoding="utf-8") as f:
            f.write(new)
        print("updated", name)
