#!/usr/bin/env python3
"""Write static pages with copyable commands. Output transcripts live with the demo."""
from html import escape
import importlib
from pathlib import Path
import re

SITE = Path(__file__).resolve().parent.parent
VERSION = "v0.6.0-dev.80"
RELEASED = "15 December 2026"
RELEASES = "https://github.com/writfold-dev/writfold/releases/"
REL = RELEASES + "tag/" + VERSION
ALT = ("Writfold’s folded paper W on forest green. Keep agent work moving across sessions. "
       f"Preview {VERSION}.")
NAV = [("/quickstart.html", "Quickstart"), ("/concepts.html", "Concepts"), ("/assurance.html", "Assurance")]
GUIDE = "https://github.com/writfold-dev/writfold/blob/main/docs/guide/"
DOCS = GUIDE + "README.md"
ISSUES = "https://github.com/writfold-dev/writfold/issues/"
MILESTONES = "https://github.com/writfold-dev/writfold/milestones"
ONE_LINER = "curl -fsSL https://writfold.dev/install.sh | sh"
DRY_RUN = ONE_LINER + " -s -- --dry-run"
_pin = re.search(r'^WRITFOLD_DEFAULT_VERSION="([^"]+)"$', (SITE / "install.sh").read_text(encoding="utf-8"), re.M)
if not _pin or "v" + _pin.group(1) != VERSION:
    raise SystemExit(f"install.sh pins {_pin.group(1) if _pin else 'nothing'}; the pages describe {VERSION}")


def head(title, desc, path):
    url = "https://writfold.dev/" + path
    preview = '' if path else '''
  <link rel="preload" href="/assets/mono.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/assets/preview.css">
  <script src="/assets/terminal.js" defer></script>'''
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <link rel="canonical" href="{url}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Writfold">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="https://writfold.dev/assets/og-image.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{ALT}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="theme-color" content="#16221E" media="(prefers-color-scheme: dark)">
  <meta name="theme-color" content="#F7F4ED" media="(prefers-color-scheme: light)">
  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
  <link rel="preload" href="/assets/inter.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/assets/site.css">{preview}
  <script src="/assets/theme.js"></script>
  <script src="/assets/copy.js" defer></script>
</head>
<body>
  <a class="skip-link" href="#main">Skip to content</a>
'''


def header(current):
    links = "".join(f'<a href="{h}"{" aria-current=\"page\"" if h == current else ""}>{t}</a>' for h, t in NAV)
    return f'''  <header class="site-header wrap">
    <a class="wordmark" href="/" aria-label="Writfold home"><picture><source srcset="/assets/writfold-icon.svg" media="(prefers-color-scheme: light)"><img src="/assets/writfold-icon-dark.svg" width="40" height="40" alt=""></picture><span>Writfold</span></a>
    <nav aria-label="Main navigation">{links}<a href="{DOCS}">Docs <span aria-hidden="true">↗</span></a><a href="https://github.com/writfold-dev/writfold">GitHub <span aria-hidden="true">↗</span></a></nav>
    <label class="theme-control" hidden><span class="visually-hidden">Theme</span><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M20.8 13.3a9 9 0 0 1-10.1-10A9 9 0 1 0 20.8 13.3Z"/></svg><select title="Theme" id="theme" aria-describedby="theme-note"><option value="system">System</option><option value="light">Light</option><option value="paper-dark">Paper Dark</option></select><span id="theme-note" class="visually-hidden">Your choice is remembered in this browser.</span></label>
  </header>
'''


FOOTER = '''  <footer class="site-footer wrap">
    <div class="footer-line">
      <span class="footer-credit">© 2026 <a href="https://tknawara.dev">Tarek Nawara</a></span>
      <a href="/quickstart.html">Quickstart</a><a href="/concepts.html">Concepts</a><a href="/assurance.html">Assurance</a><a href="/LICENSE.txt">MIT license</a><a href="/Inter-OFL.txt">Inter</a><a href="/JetBrainsMono-OFL.txt">JetBrains Mono</a><a href="https://github.com/writfold-dev/writfold">GitHub</a><a href="https://github.com/writfold-dev/writfold-dev.github.io">Website source</a>
      <span class="footer-state">Pre-release</span>
    </div>
    <p class="footer-note">No accounts, no analytics.</p>
  </footer>
</body>
</html>
'''


def page(name, title, desc, current, main):
    chrome = header(current) + main + FOOTER
    (SITE / name).write_text(head(title, desc, "" if name == "index.html" else name) + chrome, encoding="utf-8")


def guide(page, label):
    return f'<a href="{GUIDE}{page}.md">{label}</a>'


def more(*links, lead="More"):
    joined = links[0] if len(links) == 1 else ", ".join(links[:-1]) + " and " + links[-1]
    return f'<p class="guide-link"><span aria-hidden="true">→</span> {lead}: {joined}</p>'


def copy_line(command, label):
    """Show exactly what gets copied, even when the clipboard API is unavailable."""
    if not command.strip() or '\n' in command or '…' in command or command.startswith('$ '):
        raise ValueError(f'Expected one command without prompts, placeholders or output: {command!r}')
    text = escape(command)
    return (f'<div class="copy-line"><code>{text}</code>'
            f'<button type="button" class="copy" data-copy="{text}" aria-description="{escape(label)}" '
            'aria-live="polite" hidden>Copy</button></div>')


NOT_FOUND = '''  <main id="main" class="wrap error-page" tabindex="-1"><p class="eyebrow">404 / Page not found</p><h1>This page isn't in the record.</h1><p>The address may have changed, or the page may never have existed.</p><div class="actions"><a class="button" href="/">Back to the overview</a><a href="/quickstart.html">Quickstart</a><a href="/concepts.html">Concepts</a></div></main>
'''


def main():
    for name in ("home", "quickstart", "concepts", "assurance"):
        importlib.import_module(f"pages.{name}")
    page("404.html", "Page not found — Writfold", "This page is not part of writfold.dev.", None, NOT_FOUND)
    print("built")


if __name__ == "__main__":
    main()
