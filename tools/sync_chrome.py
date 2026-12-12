"""Stamp the shared site header and footer into every page.

Pages are plain static HTML and are committed as they are served. This script
only rewrites the text between the markers below, so edit the header or footer
here and run:  python tools/sync_chrome.py
"""
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
PAGES = ["index.html"] + sorted(str(p.relative_to(SITE)).replace("\\", "/")
                               for p in (SITE / "research").rglob("index.html"))

HEADER = """<header class="site-header">
    <div class="wrap">
      <a class="site-name" href="{R}">Dineth <span class="mid">Tharuka </span>Perera</a>
      <nav class="site-nav" aria-label="Main">
        <ul>
          <li><a href="{R}"{HOME}>Home</a></li>
          <li><a href="{R}#publications">Publications</a></li>
          <li><a href="{R}#research">Research</a></li>
          <li><a href="{R}Documents/Dineth_Research_CV.pdf">CV</a></li>
        </ul>
      </nav>
    </div>
  </header>"""

FOOTER = """<footer class="site-footer">
    <div class="wrap">
      <p><span class="f-name">Dineth Tharuka Perera</span><br>Department of Electrical and Electronic Engineering, University of Peradeniya</p>
      <p>&copy; 2026 Dineth Tharuka Perera<br>Last updated December 2026</p>
    </div>
  </footer>"""


def stamp(text, name, block):
    start, end = f"<!-- {name} -->", f"<!-- /{name} -->"
    a, b = text.index(start) + len(start), text.index(end)
    return text[:a] + "\n  " + block + "\n  " + text[b:]


for page in PAGES:
    path = SITE / page
    depth = page.count("/")
    R = "../" * depth if depth else "./"
    html = path.read_text(encoding="utf-8")
    if "<!-- site-header -->" not in html:
        print("skipped (no markers)", page)
        continue
    home = ' aria-current="page"' if depth == 0 else ""
    html = stamp(html, "site-header", HEADER.format(R=R, HOME=home))
    html = stamp(html, "site-footer", FOOTER)
    path.write_text(html, encoding="utf-8", newline="\n")
    print("stamped", page)
