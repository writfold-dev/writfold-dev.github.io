#!/usr/bin/env python3
"""Write the site's HTML pages from shared parts, with authoring-time highlighting.

The shared parts live here (head, header, footer, page, pre, shot, file_panel, the 404 page);
each page's copy is scripts/pages/<name>.py. Run `python3 scripts/build_pages.py` after
changing either, review the HTML it writes, then package. The committed HTML stays the publication input: nothing here
runs at publish time, fetches anything or reads the product.
"""
import sys
from html import escape
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import re
from html import unescape
from highlight import highlight
from term_glyphs import uncovered

SITE = Path(__file__).resolve().parent.parent
VERSION = "v0.6.0-dev.67"
RELEASED = "4 December 2026"
RELEASES = "https://github.com/writfold-dev/writfold/releases/"
REL = RELEASES + "tag/" + VERSION
ALT = ("The folded-W Writfold mark on navy with the headline: Deterministic agent work that resumes where it stopped. "
       f"Below it: Git-native project continuity for coding agents. Preview {VERSION}.")
NAV = [("/quickstart.html", "Quickstart"), ("/concepts.html", "Concepts"), ("/assurance.html", "Assurance")]
DOCS = "https://github.com/writfold-dev/writfold/blob/main/docs/guide/README.md"
ISSUES = "https://github.com/writfold-dev/writfold/issues/"
MILESTONES = "https://github.com/writfold-dev/writfold/milestones"

PRELOAD = '\n  <link rel="preload" href="/assets/term-Regular.woff2" as="font" type="font/woff2" crossorigin>'

def head(title, desc, path, frames=False):
    url = "https://writfold.dev/" + path
    preload = PRELOAD if frames else ""
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="dark light">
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
  <meta name="theme-color" content="#101922" media="(prefers-color-scheme: dark)">
  <meta name="theme-color" content="#F7F8F4" media="(prefers-color-scheme: light)">
  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="/assets/site.css">{preload}
  <script src="/assets/theme.js"></script>
  <script src="/assets/copy.js" defer></script>
</head>
<body>
  <a class="skip-link" href="#main">Skip to content</a>
'''

def header(current):
    links = "".join(f'<a href="{h}"{" aria-current=\"page\"" if h == current else ""}>{t}</a>' for h, t in NAV)
    return f'''  <header class="site-header wrap">
    <a class="wordmark" href="/" aria-label="Writfold home"><picture><source srcset="/assets/writfold-icon.svg" media="(prefers-color-scheme: light)"><img src="/assets/writfold-icon-dark.svg" width="40" height="40" alt=""></picture><span>writfold</span></a>
    <nav aria-label="Main navigation">{links}<a href="{DOCS}">Docs <span aria-hidden="true">↗</span></a><a href="https://github.com/writfold-dev/writfold">GitHub <span aria-hidden="true">↗</span></a></nav>
    <label class="theme-control" hidden>Theme <select id="theme" aria-describedby="theme-note"><option value="system">System</option><option value="light">Light</option><option value="paper-dark">Paper Dark</option></select><span id="theme-note" class="visually-hidden">Your choice is remembered in this browser.</span></label>
  </header>
'''

FOOTER = '''  <footer class="site-footer wrap">
    <div class="footer-line">
      <span class="footer-credit"><span class="footer-mark" aria-hidden="true"></span> © 2026 <a href="https://tknawara.dev">Tarek Nawara</a></span>
      <a href="/quickstart.html">Quickstart</a><a href="/concepts.html">Concepts</a><a href="/assurance.html">Assurance</a><a href="/LICENSE.txt">MIT license</a><a href="https://github.com/writfold-dev/writfold">GitHub</a><a href="https://github.com/writfold-dev/writfold-dev.github.io">Website source</a>
      <span class="footer-state">Pre-release</span>
    </div>
    <p class="footer-note">No accounts, no analytics.</p>
  </footer>
</body>
</html>
'''

def page(name, title, desc, current, main):
    frames = 'class="term-frame' in main
    chrome = header(current) + main + FOOTER
    (SITE / name).write_text(head(title, desc, "" if name == "index.html" else name, frames) + chrome, encoding="utf-8")

def pre(label, text, lang="session"):
    return (f'<pre class="code-panel lang-{lang}" tabindex="0" aria-label="{label}"><code>'
            f'{highlight(text.strip(chr(10)), lang)}</code></pre>')

# Captured terminal frames. Each is the <span> fragment the capture tool wrote, kept in
# scripts/frames/<name>.html. To publish a new capture, replace the file, adjust its label
# here if the picture changed, and run this script again.
FRAMES = Path(__file__).parent / "frames"
FRAME_LABELS = {
    "home": "writfold watch in its calm default frame: the runs, the plan map of the selected run, and the inspector for its next step",
}

def frame(name):
    body = (FRAMES / f"{name}.html").read_text(encoding="utf-8").rstrip("\n")
    # Every cell must come from the Writfold Term subset font, or the columns drift.
    text = unescape(re.sub(r"<[^>]+>", "", body))
    stray = uncovered(text)
    if stray:
        raise SystemExit(f"scripts/frames/{name}.html uses characters outside the terminal font: "
                         + " ".join(f"U+{ord(c):04X}" for c in stray) + "; add them to scripts/term_glyphs.py and run scripts/build_term_font.py")
    styles = set(re.findall(r"font-(?:style|weight):[^;\"]+", body)) - {"font-weight:700"}
    if styles:
        raise SystemExit(f"scripts/frames/{name}.html uses {sorted(styles)}; the terminal font has regular and bold only")
    # The widest row, in cells: the stylesheet sizes the text so that many cells fit the column.
    cols = max(len(line) for line in text.split("\n"))
    return f'<pre class="term-frame" style="--cols:{cols}" tabindex="0" aria-label="{FRAME_LABELS[name]}"><code>{body}</code></pre>'

GUIDE = "https://github.com/writfold-dev/writfold/blob/main/docs/guide/"

def guide(page, label):
    return f'<a href="{GUIDE}{page}.md">{label}</a>'

def more(*links, lead="More"):
    '''The one link out of a section.'''
    joined = links[0] if len(links) == 1 else ", ".join(links[:-1]) + " and " + links[-1]
    return f'<p class="guide-link"><span aria-hidden="true">→</span> {lead}: {joined}</p>'

# ---------------------------------------------------------------- the installer
# install.sh at the site root is served as https://writfold.dev/install.sh. Its two pin
# lines are stamped at release (README, "Releasing the installer"); the pages must name
# the same release, so a mismatch stops the build.
ONE_LINER = "curl -fsSL https://writfold.dev/install.sh | sh"
DRY_RUN = ONE_LINER + " -s -- --dry-run"
_pin = re.search(r'^WRITFOLD_DEFAULT_VERSION="([^"]+)"$', (SITE / "install.sh").read_text(encoding="utf-8"), re.M)
if not _pin or "v" + _pin.group(1) != VERSION:
    raise SystemExit(f"install.sh pins {_pin.group(1) if _pin else 'nothing'}; the pages describe {VERSION}")

def copy_line(command, label):
    '''A command with a Copy button. The button is hidden until assets/copy.js shows it,
    so without JavaScript the command is plain selectable text.'''
    return (f'<div class="copy-line"><code aria-label="{label}"><span class="syntax-prompt">$ </span>{escape(command)}</code>'
            f'<button type="button" class="copy" data-copy="{escape(command)}" hidden>Copy</button></div>')

MANUAL = f'''base={RELEASES}download/{VERSION}
curl -LO "$base/writfold-x86_64-linux-musl" -LO "$base/writfold-x86_64-linux-musl.sha256"
echo "$(cut -d' ' -f1 writfold-x86_64-linux-musl.sha256)  writfold-x86_64-linux-musl" | sha256sum -c
install -m 755 writfold-x86_64-linux-musl ~/.local/bin/writfold
claude plugin marketplace add writfold-dev/writfold
claude plugin install writfold@writfold'''

# ---------------------------------------------------------------- captures and files
# The demo repository `harbor` is kept at its real paths in scripts/examples/story/harbor/,
# and scripts/examples/story-demo.sh runs every command the pages show with the release
# binary. What it printed is kept in scripts/examples/story/output/<beat>.site.txt (shortened
# by story-trim.py); panels are cut from those files with shot(), so no output is typed by
# hand (README, "Writing pages").
STORY = Path(__file__).parent / "examples" / "story"
REPO = STORY / "harbor"
SHOTS = STORY / "output"
CAPTURED = (SHOTS / "version.txt").read_text(encoding="utf-8").split()[-1]   # the binary that printed them

def file_panel(path, lang=None, source=None):
    '''A complete file at its path in the repository.'''
    text = (source or REPO / path).read_text(encoding="utf-8")
    lang = lang or {"toml": "toml", "md": "md", "sh": "shell"}.get(path.rsplit(".", 1)[-1], "output")
    return f'<figure class="file"><figcaption>{path}</figcaption>{pre("The file " + path, text, lang)}</figure>'

def _blocks(page):
    '''The captured commands of a page, each with what it printed.'''
    blocks, cur, continued = [], None, False
    for line in (SHOTS / f"{page}.site.txt").read_text(encoding="utf-8").splitlines():
        if line.startswith("$ ") and not continued:
            cur = [line]
            blocks.append(cur)
        elif cur is not None:
            cur.append(line)
        continued = (line.startswith("$ ") or continued) and line.endswith("\\")
    return blocks

def shot(page, command, keep=None, nth=0, head=None):
    '''One captured command and its output. `command`: text its command line contains;
    `nth`: which match. `keep`: regexes of the output lines to show; `head`: or the first N.
    Lines left out become one "…" line per gap, so a panel can only be shorter than the capture.'''
    def typed(block):                      # how many lines the command itself takes
        n = 1
        while block[n - 1].endswith("\\"):
            n += 1
        return n
    found = [b for b in _blocks(page) if command in "\n".join(b[:typed(b)])]
    if len(found) <= nth:
        raise SystemExit(f"shot({page!r}, {command!r}, nth={nth}): not in the capture")
    block = found[nth]
    n = typed(block)
    out, gap = block[:n], False
    for i, line in enumerate(block[n:]):
        if line == "…" or (keep is not None and not any(re.search(rx, line) for rx in keep)) or (head is not None and i >= head):
            gap = True
            continue
        if gap:
            out.append("…")
        gap = False
        out.append(line)
    if gap:
        out.append("…")
    return "\n".join(out)

# ---------------------------------------------------------------- the pages and 404
PAGES = ("home", "quickstart", "concepts", "assurance")   # scripts/pages/<name>.py

NOT_FOUND = '''  <main id="main" class="wrap error-page" tabindex="-1"><p class="eyebrow">404 / Page not found</p><h1>This page isn't in the record.</h1><p>The address may have changed, or the page may never have existed.</p><div class="actions"><a class="button" href="/">Back to the overview</a><a href="/quickstart.html">Quickstart</a><a href="/concepts.html">Concepts</a></div></main>
'''

def main():
    import importlib
    for name in PAGES:
        importlib.import_module(f"pages.{name}")
    page("404.html", "Page not found — Writfold", "This page is not part of writfold.dev.", None, NOT_FOUND)
    print("built")


if __name__ == "__main__":
    main()
