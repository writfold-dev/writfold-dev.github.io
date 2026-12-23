#!/usr/bin/env python3
"""Write static pages with copyable commands. Output transcripts live with the demo."""
from html import escape
import importlib
from pathlib import Path
import re

SITE = Path(__file__).resolve().parent.parent
VERSION = "v0.6.0-dev.89"
RELEASED = "23 December 2026"
RELEASES = "https://github.com/writfold-dev/writfold/releases/"
REL = RELEASES + "tag/" + VERSION
ALT = f"Writfold’s folded W. An agent that can’t skip the checks. {VERSION}."
NAV = [("/quickstart.html", "Get started"), ("/how-it-works.html", "How it works")]
GUIDE = "https://github.com/writfold-dev/writfold/blob/main/docs/guide/"
DOCS = GUIDE + "README.md"
NEWS = "https://github.com/writfold-dev/writfold/blob/main/docs/news/README.md"
ONE_LINER = "curl -fsSL https://writfold.dev/install.sh | sh -s -- --agent"
CORE_ONLY = "curl -fsSL https://writfold.dev/install.sh | sh"
DRY_RUN = ONE_LINER + " --dry-run"
_pin = re.search(r'^WRITFOLD_DEFAULT_VERSION="([^"]+)"$', (SITE / "install.sh").read_text(encoding="utf-8"), re.M)
if not _pin or "v" + _pin.group(1) != VERSION:
    raise SystemExit(f"install.sh pins {_pin.group(1) if _pin else 'nothing'}; the pages describe {VERSION}")


def head(title, desc, path):
    url = "https://writfold.dev/" + path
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
  <link rel="preload" href="/assets/besley.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/assets/franklin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/assets/mono.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/assets/site.css">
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
    <nav aria-label="Main navigation">{links}<a href="{DOCS}">Docs</a><a href="https://github.com/writfold-dev/writfold">GitHub</a></nav>
    <label class="theme-control" hidden><span class="visually-hidden">Theme</span><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M20.8 13.3a9 9 0 0 1-10.1-10A9 9 0 1 0 20.8 13.3Z"/></svg><select title="Theme" id="theme" aria-describedby="theme-note"><option value="system">System</option><option value="light">Light</option><option value="paper-dark">Paper Dark</option></select><span id="theme-note" class="visually-hidden">Your choice is remembered in this browser.</span></label>
  </header>
'''


def column(title, *links):
    return f'<div><h2>{title}</h2><ul>' + ''.join(f'<li><a href="{h}">{t}</a></li>' for h, t in links) + '</ul></div>'


FOOTER = f'''  <footer class="site-footer wrap">
    <div class="footer-about">
      <p>Writfold is a pre-release. The newest is <a class="version" href="{REL}">{VERSION}</a>, of {RELEASED}.</p>
      <p>© 2026 <a href="https://tknawara.dev">Tarek Nawara</a>. <a href="/LICENSE.txt">MIT license</a>. This site uses no analytics.</p>
    </div>
    {column('Writfold', *NAV, (DOCS, 'Guides'), (GUIDE + 'changes.md', 'Release notes'))}
    {column('Project', ('https://github.com/writfold-dev/writfold', 'GitHub'), (NEWS, 'News'), ('https://github.com/writfold-dev/writfold-dev.github.io', 'Website source'))}
    {column('Fonts', ('/Besley-OFL.txt', 'Besley'), ('/LibreFranklin-OFL.txt', 'Libre Franklin'), ('/JetBrainsMono-OFL.txt', 'JetBrains Mono'))}
  </footer>
</body>
</html>
'''


def page(name, title, desc, current, main):
    chrome = header(current) + main + FOOTER
    (SITE / name).write_text(head(title, desc, "" if name == "index.html" else name) + chrome, encoding="utf-8")


def guide(page, label):
    return f'<a href="{GUIDE}{page}.md">{label}</a>'


def chapter(sid, eyebrow, title, body):
    return f'''
    <section id="{sid}" class="section" aria-labelledby="{sid}-title">
      <div class="section-heading"><p class="label">{eyebrow}</p><h2 id="{sid}-title">{title}</h2></div>
      <div>
        {body}
      </div>
    </section>'''


LONGEST = 80
COPY = ('<svg aria-hidden="true" viewBox="0 0 24 24"><path class="sheets" d="M9 9h11v12H9zM5 15H4V3h11v2"/>'
        '<path class="done" d="m5 12.5 5 5L19.5 7"/></svg>')


def copy_line(command, label):
    """Show exactly what gets copied, even when the clipboard API is unavailable."""
    if not command.strip() or '\n' in command or '…' in command or command.startswith('$ '):
        raise ValueError(f'Expected one command without prompts, placeholders or output: {command!r}')
    text = escape(command)
    # A long command may break between two words, never inside one (`--` is a word).
    words = ' '.join(f'<span>{word}</span>' for word in text.split(' ')) if len(command) > LONGEST else text
    # Past 47 characters a phone shows only the start: `wide` fades the cut end, so it does not read as whole.
    kind = 'copy-line long' if len(command) > LONGEST else 'copy-line wide' if len(command) > 47 else 'copy-line'
    return (f'<div class="{kind}" style="--n:{len(command)}"><code tabindex="0">{words}</code>'
            f'<button type="button" class="copy" data-copy="{text}" aria-label="Copy" aria-description="{escape(label)}" '
            f'title="Copy" hidden>{COPY}</button></div>')


NOT_FOUND = '''  <main id="main" class="wrap error-page" tabindex="-1"><h1>Page not found.</h1><p>The address may have changed, or it never existed.</p><div class="actions"><a class="button" href="/">Home</a><a href="/quickstart.html">Get started</a><a href="/how-it-works.html">How it works</a></div></main>
'''


def main():
    for name in ("home", "quickstart", "how"):
        importlib.import_module(f"pages.{name}")
    page("404.html", "Page not found — Writfold", "This page is not part of writfold.dev.", None, NOT_FOUND)
    print("built")


if __name__ == "__main__":
    main()
