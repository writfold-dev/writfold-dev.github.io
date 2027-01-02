#!/usr/bin/env python3
"""Generate static HTML for writfold.dev (Writfold Toolchain 2.0: tally + haft)."""
from html import escape
import importlib
from pathlib import Path
import re

SITE = Path(__file__).resolve().parent.parent

LEGACY_VERSION = "v0.7.0-dev.14"
TALLY_REPO = "https://github.com/writfold-dev/tally"
HAFT_REPO = "https://github.com/writfold-dev/haft"
WRITFOLD_REPO = "https://github.com/writfold-dev/writfold"
SITE_REPO = "https://github.com/writfold-dev/writfold-dev.github.io"

ALT = "Writfold Toolchain 2.0: tally (epistemic ledger and merge gatekeeper) and haft (pure-Mealy coding-agent harness)."

NAV = [
    ("/tally.html", "Tally", "nav-tally"),
    ("/haft.html", "Haft", "nav-haft"),
    ("/how-it-works.html", "How they compose", ""),
    ("/how-it-works.html#status", "Status", ""),
]

# Verify legacy install.sh stays intact and matches its pinned version.
_pin = re.search(r'^WRITFOLD_DEFAULT_VERSION="([^"]+)"$', (SITE / "install.sh").read_text(encoding="utf-8"), re.M)
if not _pin or "v" + _pin.group(1) != LEGACY_VERSION:
    raise SystemExit(f"install.sh pins {_pin.group(1) if _pin else 'nothing'}; expected legacy {LEGACY_VERSION}")

BRAND_MARK = (
    '<svg class="brand-mark" viewBox="0 0 100 100" aria-hidden="true">'
    '<polygon fill="var(--tally)" points="4,18 26,25 42,79 23,72"/>'
    '<polygon fill="var(--tally-2)" points="42,79 32,46 50,19 50,54"/>'
    '<polygon fill="var(--tally)" points="50,19 68,46 58,79 50,54"/>'
    '<polygon fill="var(--tally-2)" points="58,79 74,25 96,18 77,72"/>'
    '<polygon fill="var(--haft-2)" points="74,25 96,18 68,46"/>'
    '</svg>'
)

TALLY_ICON = (
    '<svg class="tool-icon" viewBox="0 0 40 40" aria-hidden="true">'
    '<rect x="3" y="3" width="34" height="34" rx="9" fill="var(--tally-soft)" stroke="var(--tally-border)"/>'
    '<path d="M12 10h6v20h-6z" fill="var(--tally)" opacity=".92"/>'
    '<path d="M22 10h6v20h-6z" fill="var(--tally-2)" opacity=".8"/>'
    '<path d="M10 15h8M10 21h8M10 26h8M22 15h8M22 21h8M22 26h8" stroke="var(--sheet)" stroke-width="2" stroke-linecap="round"/>'
    '</svg>'
)

HAFT_ICON = (
    '<svg class="tool-icon" viewBox="0 0 40 40" aria-hidden="true">'
    '<rect x="3" y="3" width="34" height="34" rx="9" fill="var(--haft-soft)" stroke="var(--haft-border)"/>'
    '<path d="M10 26l9-9 5 5-9 9H10v-5z" fill="var(--haft)"/>'
    '<path d="M21 15l7-7 4 4-7 7-4-4z" fill="var(--haft-2)" opacity=".82"/>'
    '<path d="M18 18l4 4" stroke="var(--sheet)" stroke-width="2" stroke-linecap="round"/>'
    '</svg>'
)

CSP = "default-src 'none'; style-src 'self'; script-src 'self'; img-src 'self'; font-src 'self'"


def head(title, desc, path):
    url = "https://writfold.dev/" + path
    t = escape(title)
    d = escape(desc)
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta http-equiv="Content-Security-Policy" content="{CSP}">
  <meta name="color-scheme" content="light dark">
  <title>{t}</title>
  <meta name="description" content="{d}">
  <link rel="canonical" href="{url}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Writfold Toolchain 2.0">
  <meta property="og:title" content="{t}">
  <meta property="og:description" content="{d}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="https://writfold.dev/assets/og-image.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{escape(ALT)}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="theme-color" content="#F7F4ED" media="(prefers-color-scheme: light)">
  <meta name="theme-color" content="#171614" media="(prefers-color-scheme: dark)">
  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
  <link rel="preload" href="/assets/newsreader.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/assets/inter.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/assets/mono.woff2" as="font" type="font/woff2" crossorigin>
  <script src="/assets/theme.js"></script>
  <link rel="stylesheet" href="/assets/site.css">
  <script src="/assets/site.js" defer></script>
</head>
<body>
  <a class="skip" href="#main">Skip to content</a>
'''


def header(current):
    items = []
    for href, label, cls in NAV:
        attrs = []
        if cls:
            attrs.append(f'class="{cls}"')
        if href == current:
            attrs.append('aria-current="page"')
        a = (" " + " ".join(attrs)) if attrs else ""
        items.append(f'<li><a href="{href}"{a}>{label}</a></li>')
    return f'''  <header class="top">
    <a class="brand" href="/" aria-label="Writfold Toolchain 2.0 home">{BRAND_MARK}<span>writfold</span><span class="brand-pill">2.0</span></a>
    <div class="top-right">
      <nav aria-label="Primary"><ul>{"".join(items)}</ul></nav>
      <div class="theme-switch" hidden>
        <button type="button" class="theme-btn" id="theme-toggle" aria-label="Switch color theme">Theme: Auto</button>
      </div>
    </div>
  </header>
'''


def column(title, *links):
    rows = "".join(f'<li><a href="{h}">{t}</a></li>' for h, t in links)
    return f'<div><h2>{title}</h2><ul>{rows}</ul></div>'


FOOTER = f'''  <footer class="site-footer">
    <div class="footer-about">
      <p><strong>Writfold Toolchain 2.0</strong> houses <code>tally</code> and <code>haft</code> — currently in design, RFC, and world-charter specification (built right after tauten 3.0).</p>
      <p>© 2027 <a href="https://tknawara.dev">Tarek Nawara</a> · <a href="/LICENSE.txt">MIT license</a> · No analytics, no third-party requests.</p>
    </div>
    {column("Toolchain 2.0", ("/", "Overview"), ("/tally.html", "Tally"), ("/haft.html", "Haft"), ("/how-it-works.html", "How they compose"))}
    {column("Repositories", (TALLY_REPO, "tally on GitHub"), (HAFT_REPO, "haft on GitHub"), (WRITFOLD_REPO, "Legacy 1.x archive"), (SITE_REPO, "Website source"))}
    {column("Fonts & Legacy", ("/Newsreader-OFL.txt", "Newsreader"), ("/Inter-OFL.txt", "Inter"), ("/JetBrainsMono-OFL.txt", "JetBrains Mono"), ("/install.sh", f"Legacy 1.x install.sh"))}
  </footer>
</body>
</html>
'''


def page(name, title, desc, current, main):
    path = "" if name == "index.html" else name
    (SITE / name).write_text(head(title, desc, path) + header(current) + main + FOOTER, encoding="utf-8")


NOT_FOUND = '''  <main id="main" class="error-page" tabindex="-1">
    <p class="eyebrow"><span class="dot" aria-hidden="true"></span>404 · Not found</p>
    <h1>Page not found.</h1>
    <p class="lede">Writfold moved from its 1.x monolith to Toolchain 2.0 (<code>tally</code> + <code>haft</code>). The address may have moved, or never existed.</p>
    <div class="hero-actions">
      <a class="btn btn-primary" href="/">Toolchain 2.0 overview</a>
      <a class="btn btn-tally" href="/tally.html">Tally</a>
      <a class="btn btn-haft" href="/haft.html">Haft</a>
      <a class="btn" href="/how-it-works.html">How they compose</a>
    </div>
  </main>
'''

QUICKSTART_STUB = f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta http-equiv="refresh" content="0; url=/how-it-works.html#status">
  <title>Moved — Writfold Toolchain 2.0</title>
  <link rel="canonical" href="https://writfold.dev/how-it-works.html#status">
  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="/assets/site.css">
</head>
<body>
  <main id="main" class="error-page">
    <h1>Writfold moved to Toolchain 2.0.</h1>
    <p class="lede"><code>tally</code> and <code>haft</code> replace the 1.x monolith and are currently in specification before implementation. Continue to <a href="/how-it-works.html#status">status &amp; legacy 1.x</a>.</p>
  </main>
</body>
</html>
'''


def main():
    for name in ("home", "tally", "haft", "how"):
        importlib.import_module(f"pages.{name}")
    page("404.html", "Page not found — Writfold Toolchain 2.0", "This page is not part of writfold.dev.", None, NOT_FOUND)
    (SITE / "quickstart.html").write_text(QUICKSTART_STUB, encoding="utf-8")
    print("built")


if __name__ == "__main__":
    main()
