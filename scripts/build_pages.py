#!/usr/bin/env python3
"""Write the site's HTML pages from shared parts, with authoring-time highlighting.

Run `python3 scripts/build_pages.py` after changing copy here, review the HTML it
writes, then package. The committed HTML stays the publication input: nothing here
runs at publish time, fetches anything or reads the product.
"""
import sys
from html import escape
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import json
import re
from html import unescape
from highlight import highlight
from term_glyphs import uncovered
import diagrams

SITE = Path(__file__).resolve().parent.parent
VERSION = "v0.6.0-dev.63"
RELEASED = "2 December 2026"
RELEASES = "https://github.com/writfold-dev/writfold/releases/"
REL = RELEASES + "tag/" + VERSION
ALT = ("The folded-W Writfold mark on navy with the headline: Deterministic agent work that resumes where it stopped. "
       f"Below it: Git-native project continuity for coding agents. Preview {VERSION}.")
NAV = [("/", "Overview"), ("/how.html", "How it works")]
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
    <nav aria-label="Main navigation">{links}<a href="https://github.com/writfold-dev/writfold">GitHub</a></nav>
    <label class="theme-control" hidden>Theme <select id="theme" aria-describedby="theme-note"><option value="system">System</option><option value="light">Light</option><option value="paper-dark">Paper Dark</option></select><span id="theme-note" class="visually-hidden">Your choice is remembered in this browser.</span></label>
  </header>
'''

FOOTER = '''  <footer class="site-footer wrap">
    <div class="footer-line">
      <span class="footer-credit"><span class="footer-mark" aria-hidden="true"></span> © 2026 <a href="https://tknawara.dev">Tarek Nawara</a></span>
      <a href="/how.html">How it works</a><a href="/LICENSE.txt">MIT license</a><a href="https://github.com/writfold-dev/writfold">GitHub</a><a href="https://github.com/writfold-dev/writfold-dev.github.io">Website source</a>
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
    if 'class="docs wrap wide"' in main:  # the rail pages are wider; their header and footer follow
        chrome = chrome.replace('site-header wrap"', 'site-header wrap wide"').replace('site-footer wrap"', 'site-footer wrap wide"')
    (SITE / name).write_text(head(title, desc, "" if name == "index.html" else name, frames) + chrome, encoding="utf-8")

def pre(label, text, lang="session"):
    return (f'<pre class="code-panel lang-{lang}" tabindex="0" aria-label="{label}"><code>'
            f'{highlight(text.strip(chr(10)), lang)}</code></pre>')

def pill(text, kind):
    return f'<span class="pill pill-{kind}">{text}</span>'

ANSWER = f'''<figure id="example" class="visual">
        <figcaption><span class="chip chip-parts">Illustration</span> Invented content, in the shape <code>kb why</code> prints. The evidence is code pinned at a commit, flagged because those lines have moved.</figcaption>
        <div class="card answer">
          <p class="card-cmd"><code><span class="syntax-prompt">$ </span>writfold kb why "batch writes"</code></p>
          <p class="answer-head">{pill("accepted", "ok")} <strong>Batch ledger writes</strong> <span class="src">proposals/decision/2026-11-02-batch-writes/proposal.md:5</span></p>
          <dl class="answer-rows">
            <div><dt>Decided</dt><dd>by api-review on 2026-11-05 <span class="src">:11</span></dd></div>
            <div><dt>Why</dt><dd>One transaction per 500 rows keeps replay under a minute. <span class="src">:25</span></dd></div>
            <div><dt>Evidence</dt><dd><code>harbor src/ledger.rs:40-72</code> {pill("moved → 44-76", "warn")} <span class="src">:31</span></dd></div>
          </dl>
          <ul class="card-foot"><li>31 of 31 records examined</li><li>nothing omitted</li><li class="warn">1 source stale</li></ul>
        </div>
      </figure>'''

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
    return f'<p class="guide-link"><span aria-hidden="true">→</span> {lead}: {" and ".join(links)}</p>'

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

# ---------------------------------------------------------------- index
DESC_HOME = ("Writfold keeps a coding agent's memory, plans, checks and reflections as plain files in Git, "
             f"so a fresh session can pick the work up, see what is owed and recheck it. Preview: {VERSION}.")
index = f'''  <main id="main" class="wrap" tabindex="-1">
    <section class="hero" aria-labelledby="hero-title">
      <p class="eyebrow">Git-native project continuity for coding agents</p>
      <h1 id="hero-title">Keep agent work moving<br><span>across sessions.</span></h1>
      <p class="lede">Writfold keeps project memory, plans, checks and reflections as plain files in Git. A fresh session can recover the work, see what is still owed, and recheck evidence when its inputs change.</p>
      <div class="two-up cols-3">
        <div class="capability"><h2>Remember</h2><p>A new session reads a short brief and the run&rsquo;s last checkpoint, not the whole project, and asks why something was decided. Every answer names its source and says when that source has moved. Commit and push the run&rsquo;s files, and it resumes on any machine.</p></div>
        <div class="capability"><h2>Verify</h2><p>Not the model: the process around it. Each check leaves a receipt tied to the exact bytes it checked, and what is done, owed or stale is computed from files in Git, the same on every machine. A receiver can re-judge the required gates itself with <code>handoff check</code>.</p></div>
        <div class="capability"><h2>Improve</h2><p>A run can end with a recorded reflection and up to three cited proposals for you to accept or drop. That is feedback through records you review: no model is trained, and reuse of past lessons is <a href="{ISSUES}108">planned</a>, not claimed.</p></div>
      </div>
      <div class="hero-install">
        {copy_line(ONE_LINER, "Install command")}
        <p class="fine-print">Prints its plan first; asks before touching <code>~/.claude</code>. <a href="#try">What it does <span aria-hidden="true">→</span></a></p>
      </div>
      <p class="maturity"><span class="badge badge-today">Preview</span> <span><a href="{REL}">{VERSION}</a>, {RELEASED}. Linux x86_64 or WSL2. <a href="/how.html">How it works</a> · <a href="#preview">Status</a></span></p>
    </section>

    <section id="problems" class="section" aria-labelledby="problems-title">
      <div class="section-heading"><p class="eyebrow">What it solves</p><h2 id="problems-title">Two problems, one set of files in Git</h2></div>
      <div class="two-up">
        <div class="capability"><h2><a href="#deterministic">Runs that come out the same</a></h2><p>An agent&rsquo;s run is a graph of steps, each owing checks you define. Where the run stands is folded from files that are only ever added, so the same files give the same answer on every machine, never a model&rsquo;s guess. The fold is proved in Lean and its file protocol model-checked in TLA+.</p></div>
        <div class="capability"><h2><a href="#ladder">A project that speaks its own words</a></h2><p>The ontology ladder: declare your kinds of thing, how they relate and change, and the rules that hold them. The knowledge base is then read, queried and guarded in those words: a record that does not fit is flagged, a write that would not fit is refused, and a rule is a gate.</p></div>
      </div>
    </section>

    <section id="deterministic" class="section" aria-labelledby="deterministic-title">
      <div class="section-heading"><p class="eyebrow">Run determinism</p><h2 id="deterministic-title">A plan the agent walks, with checks that leave receipts</h2><p>What the agent writes is its own; what Writfold says about it is derived from the records, never from a model.</p><p>Each task is a run with a plan: a graph of steps, spliced from templates and from the skills the agent loads. Each step names its gates: checks you define, such as your tests. The run&rsquo;s files are only ever added, and every read folds them into the same plan, on any machine, in any order Git lists them. <code>writfold watch</code> shows the plan in your terminal.</p></div>
      <figure class="example"><figcaption><span class="chip chip-today">Captured</span> <code>writfold watch</code> on a demo project. Drawn in a subset of DejaVu Sans Mono (<a href="/assets/term-LICENSE.txt">licence</a>).</figcaption>{frame("home")}</figure>
      <dl class="callouts">
        <div><dt><code>✓</code> Done, and its checks still hold</dt><dd>A step is recorded done only when every gate it owes is met. A gate met by a statement or a waiver is shown as attested or waived, never as passed, and a step whose checked bytes have since changed is flagged stale.</dd></div>
        <div><dt><code>!</code> Done, but something moved</dt><dd>A later edit changed the bytes a gate checked.</dd></div>
        <div><dt><code>▶</code> Next</dt><dd>The step to pick up.</dd></div>
      </dl>
      <p>A finished plan says how it finished: <code>complete</code>, <code>complete-with-exceptions</code>, <code>policy-moved</code>.</p>
      <p class="fine-print">Gates report; they block nothing by themselves. A guard rule you add can deny a command such as <code>git commit</code> until they are met, and <a href="/how/policy.html">your policy</a> says which outcomes meet a gate.</p>
      {more('<a href="/how.html">a short example, and the files and commands behind this</a>')}
    </section>

    <section id="ladder" class="section" aria-labelledby="ladder-title">
      <div class="section-heading"><p class="eyebrow">The ontology ladder</p><h2 id="ladder-title">Taxonomy, ontology, knowledge base, guardrails</h2><p>Your team&rsquo;s words, in four rungs, each built on the one below: the kinds of thing there are, how they relate and change, the records that are instances of both, and the rules that hold all three. Declaring is optional at every rung; a knowledge base with no vocabulary behaves as it always did.</p></div>
      <figure class="diagram-figure">{diagrams.ladder()}<figcaption><span class="chip chip-parts">Drawing</span> Each rung declares its words in TOML under <code>.writfold/vocabulary/</code>, flags the records that do not fit when it reads, and refuses the writes that would not fit.</figcaption></figure>
      <dl class="callouts">
        <div><dt><code>is_a</code> Declared</dt><dd>Kinds in a tree with required and typed fields, relations with their ends and counts, lifecycles whose states change only along declared edges. A mistake is reported at the line where it was made.</dd></div>
        <div><dt><code>find --where</code> Asked</dt><dd>Records by kind, state, field and link, paths between them, and what a record may do next. Every row cites the declaration and the link behind it, and &ldquo;none&rdquo; is said only after every record was read.</dd></div>
        <div><dt><code>[needs]</code> Held</dt><dd>A query is a gate (<code>--expect none</code>), and a lifecycle edge can need that gate passed for the very record that crosses it. A receipt goes stale when anything it read moves.</dd></div>
      </dl>
      {more('<a href="/how/ladder.html">the four rungs on a demo, with real output</a>', guide("ontology-ladder", "the ladder guide"))}
    </section>

    <section id="resumable" class="section" aria-labelledby="resumable-title">
      <div class="section-heading"><p class="eyebrow">Resumable</p><h2 id="resumable-title">A new session reads a brief, not the project</h2><p>Three commands carry work from one session to the next.</p></div>
      <dl class="callouts">
        <div><dt><code>kb checkpoint</code></dt><dd>Writes a note into the run for the next session.</dd></div>
        <div><dt><code>kb resume</code></dt><dd>Shows where the run stopped: its last notes, plan step and owed gates.</dd></div>
        <div><dt><code>kb brief</code></dt><dd>Shows where the project stands. The Claude Code plugin adds it at session start.</dd></div>
      </dl>
      <p>The agent can also ask why something was decided. Every line of the answer names its source, and says so when that source has moved.</p>
      {ANSWER}
    </section>

    <section id="git" class="section" aria-labelledby="git-title">
      <div class="section-heading"><p class="eyebrow">No server</p><h2 id="git-title">Plain files in Git, and one binary</h2></div>
      <div class="three-up">
        <div class="capability"><h3>Git is the source of truth</h3><p>Decisions, tickets, runs and receipts are Markdown and JSON files. Writfold writes them and leaves the commit to you.</p></div>
        <div class="capability"><h3>Nothing else to run</h3><p>No server and no account. A new machine needs <code>git clone</code> and the binary.</p></div>
        <div class="capability"><h3>Your agent stays yours</h3><p>It keeps its own loop and model. Writfold records and reports; it runs no model and sends nothing.</p></div>
      </div>
    </section>

    <section id="try" class="section" aria-labelledby="try-title">
      <div class="section-heading"><p class="eyebrow">Try it</p><h2 id="try-title">Install</h2><p>Linux x86_64 or WSL2.</p></div>
      {copy_line(ONE_LINER, "Install command")}
      <p>The installer prints its plan first, with every path it will touch. Then it:</p>
      <ul class="steps">
        <li>downloads <code>writfold-x86_64-linux-musl</code> and its <code>.sha256</code> from the GitHub release into a temporary directory;</li>
        <li>checks the SHA-256 before installing anything;</li>
        <li>writes one file, <code>~/.local/bin/writfold</code>;</li>
        <li>asks before adding the Claude Code plugin. That step runs the <code>claude</code> CLI, which writes under <code>~/.claude</code>. With no terminal to ask on, it is skipped and the two commands are printed.</li>
      </ul>
      <p>It does not use sudo and does not edit your shell startup files. <a href="/install.sh">Read the script</a>, or see the plan without installing:</p>
      {copy_line(DRY_RUN, "Dry-run command")}
      <p class="fine-print">Options: <code>--no-plugin</code>, <code>--plugin</code>, <code>--yes</code>, <code>--prefix DIR</code>, <code>--version V</code>.</p>
      <details class="manual"><summary>Prefer to do it by hand?</summary>
        {pre("Manual download and install commands", MANUAL, "shell")}
        <p class="fine-print">These are the same steps the installer performs.</p>
      </details>
      <p class="boundary">Pre-release, for one person and their agents: formats and commands may still change. Setup is in the <a href="https://github.com/writfold-dev/writfold#readme">README</a>.</p>
    </section>

    <section id="preview" class="section" aria-labelledby="preview-title">
      <div class="section-heading"><p class="eyebrow">Status</p><h2 id="preview-title">Preview {VERSION}</h2><p>Released {RELEASED}, for Linux x86_64 or WSL2. A pre-release: formats and commands may still change.</p></div>
      <ul class="steps">
        <li><a href="{GUIDE}changes.md">Release notes</a>: what changed in each release</li>
        <li><a href="{RELEASES}">Releases</a>: every binary and its checksum</li>
        <li><a href="{GUIDE}README.md">What is built</a>: the status of each guide</li>
        <li><a href="{MILESTONES}">What is planned</a>: the milestones on GitHub</li>
      </ul>
    </section>
  </main>
'''
page("index.html", "Writfold — Git-native project continuity for coding agents", DESC_HOME, "/", index)

# ---------------------------------------------------------------- how
# How it works follows one run in one demo repository, `harbor`, in rail order. The
# repository's files are kept in scripts/examples/story/harbor/ at their real paths, and
# scripts/examples/story-demo.sh builds the repository and runs every command shown, with
# the release binary. What it printed is kept in scripts/examples/story/output/<page>.site.txt
# (shortened by story-trim.py); the panels below are cut from those files with shot(), so
# no output on these pages is typed by hand (README, "Writing pages").
STORY = Path(__file__).parent / "examples" / "story"
REPO = STORY / "harbor"
SHOTS = STORY / "output"

def how_href(slug):
    return "/how.html" if slug is None else f"/how/{slug}.html"

# Every file of the repository a page talks about: (path, page that explains it, what it is).
# A path ending in "/" is a directory Writfold writes; "~" marks one outside the repository.
TREE = [
    (".claude/skills/review/SKILL.md", "skills", "the review skill"),
    (".writfold/gates/unit.toml", "gates", "gate: the unit tests"),
    (".writfold/gates/research.toml", "policy", "gate: a statement that the research was read"),
    (".writfold/gates/findings.toml", "skills", "gate: a statement of what the review found"),
    (".writfold/gates/commit-format.toml", "delivery", "gate: the shape of a commit message"),
    (".writfold/gates/commit_format.sh", "delivery", "the script that gate runs"),
    (".writfold/gates/decommission.toml", "ladder", "gate: a query over the inventory"),
    (".writfold/plans/change.toml", "plans", "plan: implement, commit, tidy up"),
    (".writfold/plans/required.toml", "policy", "every plan starts with research"),
    (".writfold/plans/research.toml", "policy", "plan: the research step"),
    (".writfold/plans/review.toml", "skills", "plan: the review steps"),
    (".writfold/guards/commit-needs-gates.toml", "guards", "guard rule on git commit"),
    (".writfold/deliveries/commit-message.toml", "delivery", "delivery mode: a commit message"),
    (".writfold/deliveries/deny-external.toml", "delivery", "what an outside reader must not see"),
    (".writfold/stores/scratch.toml", "stores", "a store for disposable evidence"),
    (".writfold/vocabulary/kinds/workload.toml", "ladder", "kind: anything that runs"),
    (".writfold/vocabulary/kinds/service.toml", "ladder", "kind: a service"),
    (".writfold/vocabulary/kinds/database.toml", "ladder", "kind: a database"),
    (".writfold/vocabulary/relations/depends-on.toml", "ladder", "relation: service to workload"),
    (".writfold/vocabulary/lifecycles/service.toml", "ladder", "the states a service moves through"),
    ("docs/research/batch-writes.md", "policy", "the research note"),
    ("inventory/assets/harbor-api.json", "ladder", "asset: the billing API"),
    ("inventory/assets/harbor-worker.json", "ladder", "asset: the ledger worker"),
    ("inventory/assets/harbor-db.json", "ladder", "asset: the ledger database"),
    ("inventory/relationships/", "ladder", "one file per link between assets"),
    ("runs/run-…/checkpoint.md", "checkpoints", "the run&rsquo;s notes"),
    ("runs/run-…/gates/", "gates", "receipts"),
    ("runs/run-…/statements/", "policy", "statements"),
    ("runs/run-…/plan/", "plans", "the steps and what closed each"),
    ("runs/run-…/policy/", "policy", "the policy the run was set under"),
    ("runs/run-…/deliveries/", "delivery", "drafts and their checks"),
    ("runs/run-…/artifacts/", "stores", "pointers into the store"),
    ("src/ledger.rs", None, "the code the task changes"),
    ("Cargo.toml", None, ""),
]
WRITTEN = ("inventory/", "runs/")   # Writfold writes these; the rest you write

def tree(here=(), near=None, slug=None):
    '''The repository as a nested list. `here`: paths this page explains, marked. `near`: the
    other paths to show (None: every path); the rest is one "…" row linking the whole tree.'''
    rows = [r for r in TREE if near is None or r[0] in here or r[0] in near]
    missing = [p for p in list(here) + list(near or ()) if p not in [r[0] for r in TREE]]
    if missing:
        raise SystemExit(f"tree(): not in TREE: {missing}")
    def node(prefix, items, depth):
        out, seen = [], []
        for path, _, _ in items:
            head = path[len(prefix):].split("/")[0]
            if head not in seen:
                seen.append(head)
        for head in seen:
            under = [r for r in items if r[0][len(prefix):].split("/")[0] == head]
            path, page, note = under[0]
            if len(under) == 1 and path == prefix + head:      # a file
                mark = ' class="here"' if path in here else ""
                name = f"<code>{head}</code>"
                if page and page != slug and path not in here:
                    name = f'<a href="{how_href(page)}">{name}</a>'
                you = ' <span class="visually-hidden">(this page)</span>' if path in here else ""
                out.append(f"<li{mark}>{name}{you}{f' <span>{note}</span>' if note else ''}</li>")
                continue
            label = head + "/"
            while True:                                         # fold a/b/ when a holds only b
                heads = {r[0][len(prefix + label):].split("/")[0] for r in under}
                sole = next(iter(heads))
                if len(heads) != 1 or not sole or all(r[0] == prefix + label + sole for r in under):
                    break
                label += sole + "/"
            if all(r[0] == prefix + label for r in under):     # a directory row of its own
                path, page, note = under[0]
                name = f"<code>{label}</code>"
                if page and page != slug:
                    name = f'<a href="{how_href(page)}">{name}</a>'
                out.append(f"<li>{name} <span>{note}</span></li>")
                continue
            wrote = ' <span class="chip">written by Writfold</span>' if depth == 0 and label.startswith(WRITTEN) else ""
            out.append(f'<li class="dir"><code>{label}</code>{wrote}<ul>{node(prefix + label, under, depth + 1)}</ul></li>')
        return "".join(out)
    rest = "" if near is None else '<li class="rest"><a href="/how.html#repository">… the whole repository</a></li>'
    return f'<ul class="tree"><li class="dir"><code>harbor/</code><ul>{node("", rows, 0)}{rest}</ul></li></ul>'

def where(here, near):
    '''"Where this sits": the page's files in the repository, beside the files they connect to.'''
    return (f'<figure class="where"><figcaption>Where this sits</figcaption>{tree(here, near)}</figure>')

def file_panel(path, lang=None, names=(), source=None):
    '''A complete file at its path in the repository. `names`: (word in the file, what it
    names, page or None) rows, listed under the file as "This file names".'''
    text = (source or REPO / path).read_text(encoding="utf-8")
    lang = lang or {"toml": "toml", "md": "md", "sh": "shell"}.get(path.rsplit(".", 1)[-1], "output")
    refs = ""
    if names:
        for word, _, _ in names:
            if word not in text:
                raise SystemExit(f"{path} does not contain {word!r}")
        items = "".join(
            f'<li><code>{escape(word)}</code> <span aria-hidden="true">→</span> '
            + (f'<a href="{how_href(page)}">{target}</a>' if page else target) + "</li>"
            for word, target, page in names)
        refs = f'<div class="names"><p>This file names</p><ul>{items}</ul></div>'
    return f'<figure class="file"><figcaption>{path}</figcaption>{pre("The file " + path, text, lang)}{refs}</figure>'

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

def steps(*items):
    '''Numbered steps: a caption, then one or more captured commands in one panel.'''
    rows = "".join(f'<li><p>{caption}</p>{pre("Command and its output", text)}</li>' for caption, text in items)
    return f'<ol class="cmds wrap steps-run">{rows}</ol>'

# The run so far, drawn from `plan status` as captured at the end of each page.
STEP_PAGE = {"research": "policy", "read-diff": "skills", "findings": "skills",
             "implement": "guards", "commit": "delivery", "tidy-up": "ladder"}
STATE_WORD = {"done": "done", "current": "current", "later": "later"}

def strip(page):
    text = (SHOTS / f"{page}.plan.txt").read_text(encoding="utf-8")
    found = re.findall(r"^step (\S+) \[(done|current|later)\]", text, re.M)
    plan = re.search(r"^plan (\S+)", text, re.M)
    if not found:
        body = '<li class="later">no plan yet</li>'
    else:
        body = ""
        for path, state in found:
            name = path.rsplit("/", 1)[-1]
            sub = " sub" if path.count("/") > 1 else ""
            link = f'<a href="{how_href(STEP_PAGE[name])}">{name}</a>' if STEP_PAGE[name] != page else name
            body += f'<li class="{state}{sub}">{link} <small>{STATE_WORD[state]}</small></li>'
    word = f' <span class="strip-word">plan {plan.group(1)}</span>' if plan and found else ""
    return (f'<nav class="strip" aria-label="The run so far"><p><span class="chip chip-parts">From real output</span> '
            f'The run <a href="/how.html#run">Batch ledger writes</a> at the end of this page{word}</p><ol>{body}</ol></nav>')

def part(sid, title, text, files, where_html, steps_html, link, page, figure=None, caption=None):
    '''One page: the run so far, the files with where they sit, then the commands.'''
    drawing = (f'<figure class="diagram-figure">{figure}<figcaption><span class="chip chip-parts">Drawing</span> {caption}</figcaption></figure>'
               if figure else "")
    files_html = f'<div class="pair-files">{"".join(files)}</div>' if files else ""
    return f'''
    <section id="{sid}" class="section" aria-labelledby="{sid}-title">
      <div class="section-heading"><h2 id="{sid}-title">{title}</h2><p>{text}</p></div>
      {drawing}
      {f'<div class="pair sits">{files_html}{where_html}</div>' if files or where_html else ""}
      <h3 class="subhead" id="{sid}-run">In the run</h3>
      {steps_html}
      {strip(page)}
      {link}
    </section>
'''

R = "runs/run-…/"
HOW = "".join([
    part("gates", "A gate is a check that leaves a receipt",
         "This gate runs harbor&rsquo;s unit tests. Its receipt is tied to the files in <code>scope</code>: edit one of them, and the gate is owed again.",
         [file_panel(".writfold/gates/unit.toml", names=[
             ('"src/**"', "the files the receipt is tied to: <code>src/ledger.rs</code>, <code>src/lib.rs</code>", None)])],
         where([".writfold/gates/unit.toml"], [".writfold/plans/change.toml", ".writfold/guards/commit-needs-gates.toml", R + "gates/", "src/ledger.rs", "Cargo.toml"]),
         steps(("Which files does the scope cover?", shot("gates", "policy --paths unit", head=3)),
               ("Run the check. The receipt names the commit and the bytes it checked.", shot("gates", "gate run unit", head=1)),
               ("See where every gate stands. No plan is set yet, so the run owes every gate in the repository.",
                shot("gates", "gate status", keep=[r"^gate (unit|research|findings)", r"next: .*attest research"]))),
         more(guide("gates", "the gates guide"), lead="Every key and gate kind"), "gates"),
    part("plan", "A plan is a list of steps and the gates each one owes",
         "Each line is a step name, then what it owes. Writfold records the steps. The agent does the work.",
         [file_panel(".writfold/plans/change.toml", names=[
             ("implement: unit", "the gate <code>.writfold/gates/unit.toml</code>", "gates"),
             ("deliver:commit-message", "the mode <code>.writfold/deliveries/commit-message.toml</code>", "delivery"),
             ("tidy-up:", "nothing: a step may owe no gate", None)])],
         where([".writfold/plans/change.toml"], [".writfold/gates/unit.toml", ".writfold/deliveries/commit-message.toml", ".writfold/plans/required.toml", ".writfold/plans/research.toml", R + "plan/"]),
         steps(("Give the run this plan. The first step, <code>research</code>, is not in the file: <a href=\"/how/policy.html\">the policy</a> puts it at the start of every plan.",
                shot("plans", "plan set change", keep=[r"^step", r"^plan", r"next:"])),
               ("Record the current step as done. Refused while it owes a gate.", shot("plans", "plan advance", keep=[r"not advanced"]))),
         more(guide("run-graph", "the plan guide"), lead="Templates, skipping, loops and required steps"), "plans",
         figure=diagrams.rungraph(),
         caption="How a run&rsquo;s plan is read, drawn from this run a little later, once <a href=\"/how/skills.html\">the review skill</a> has added its steps. Which step is current and what is done are proved kernels; the files, merges between clones and a crash between any two writes are model-checked in TLA+."),
    part("policy", "Your policy says what counts",
         "You decide what adequate work means; Writfold holds no opinion of its own. Here every plan starts with a research step that cannot be skipped, and its gate takes a statement and no waiver.",
         [file_panel(".writfold/plans/required.toml", names=[
              ('start = ["research"]', "the plan <code>.writfold/plans/research.toml</code>, put first in every plan", None)]),
          file_panel(".writfold/plans/research.toml", names=[
              ("research: research", "the gate <code>.writfold/gates/research.toml</code>", None)]),
          file_panel(".writfold/gates/research.toml", names=[
              ('"docs/research/**"', "the note <code>docs/research/batch-writes.md</code>", None),
              ('accept = ["attested"]', "only a statement meets it; a waiver does not", None)])],
         where([".writfold/plans/required.toml", ".writfold/plans/research.toml", ".writfold/gates/research.toml"],
               ["docs/research/batch-writes.md", ".writfold/plans/change.toml", R + "statements/", R + "policy/"]),
         steps(("A waiver is refused. The refusal cites the line of the gate file.", shot("policy", "gate waive research")),
               ("So is skipping the step.", shot("policy", "plan skip", keep=[r"not skipped"])),
               ("The agent reads the note and says so. A statement is recorded as a statement, never as a pass.",
                shot("policy", "gate attest research", keep=[r"^gate", r"attested:"])),
               ("Now the step closes, and <code>implement</code> is current.", shot("policy", "plan advance", keep=[r"^step", r"^plan"])),
               ("The whole policy on one screen. The run pinned the gates it was set under.", shot("policy", "kb policy", keep=[r"^required", r"^gate", r"pin:", r"^guard"], nth=0))),
         more(guide("policy", "the policy guide"), lead="Checklists, pinned policy and an example to start from"), "policy"),
    part("skill", "A skill adds its own steps",
         "A Claude Code skill can carry one line that adds steps to the plan when the skill loads. The steps come from a plan file of their own.",
         [file_panel(".claude/skills/review/SKILL.md", names=[
              ("writfold kb plan use review", "the plan <code>.writfold/plans/review.toml</code>", None)]),
          file_panel(".writfold/plans/review.toml", names=[
              ("findings: findings", "the gate <code>.writfold/gates/findings.toml</code>", None)]),
          file_panel(".writfold/gates/findings.toml")],
         where([".claude/skills/review/SKILL.md", ".writfold/plans/review.toml", ".writfold/gates/findings.toml"],
               [".writfold/plans/change.toml", "src/ledger.rs", R + "plan/"]),
         steps(("The agent has made the change: one constant in <code>src/ledger.rs</code>.", shot("skills", "git diff --stat")),
               ("It loads the review skill, which runs its line. The review steps are added under <code>implement</code>, before it.",
                shot("skills", "plan use review", keep=[r"^step", r"^plan", r"spliced"])),
               ("Running the line again adds nothing.", shot("skills", "plan use review", keep=[r"already spliced"], nth=1)),
               ("The agent walks the new steps like any other: read the diff, then state what it found.",
                shot("skills", "plan advance", keep=[r"read-diff", r"findings \[current\]", r"next:"]) + "\n"
                + shot("skills", "gate attest findings", keep=[r"^gate"]) + "\n"
                + shot("skills", "plan advance", keep=[r"findings \[done\]", r"implement \[current\]", r"next:", r"^plan"], nth=1))),
         more(guide("skills", "the skills guide"), lead="Writing a skill"), "skills"),
    part("guard", "A guard rule holds a command until the gates are met",
         "With the Claude Code plugin, this rule denies <code>git commit</code> and <code>git push</code> while the run owes a gate. It only sees the commands Claude Code shows it, so it is a guard, not a lock.",
         [file_panel(".writfold/guards/commit-needs-gates.toml", names=[
             ('"gates.met"', "every gate the plan&rsquo;s steps name: <code>research</code>, <code>findings</code>, <code>unit</code>", None),
             ('"run.current"', "the session&rsquo;s run", "sessions")])],
         where([".writfold/guards/commit-needs-gates.toml"], [".writfold/gates/unit.toml", ".writfold/gates/research.toml", ".writfold/gates/findings.toml", "src/ledger.rs"]),
         steps(("The agent tries to commit. The edit to <code>src/ledger.rs</code> made the <code>unit</code> receipt stale, so the rule denies it and names the command that meets the gate. This asks for the decision the hook makes.",
                shot("guards", "guard check", head=1)),
               ("Run the gate again, on the changed file.", shot("guards", "gate run unit", head=1)),
               ("Now the commit passes the rule.", shot("guards", "guard check", head=1, nth=1)),
               ("And <code>implement</code> closes.", shot("guards", "plan advance", keep=[r"implement \[done\]", r"commit \[current\]", r"next:"]))),
         more(guide("hooks", "the hooks guide"), lead="Every key and requirement"), "guards"),
    part("deliver", "A delivery mode checks a draft before you send it",
         "This mode checks a commit message. Writfold checks the exact text and sends nothing: committing stays with you or your agent.",
         [file_panel(".writfold/deliveries/commit-message.toml", names=[
              ('"references.denied"', "the deny list <code>.writfold/deliveries/deny-external.toml</code>", None),
              ('"commit-format"', "the gate <code>.writfold/gates/commit-format.toml</code>, which runs <code>commit_format.sh</code> on the draft", None)]),
          file_panel(".writfold/deliveries/deny-external.toml"),
          file_panel("~/msg.txt", lang="md", source=STORY / "drafts" / "commit-message.txt")],
         where([".writfold/deliveries/commit-message.toml", ".writfold/deliveries/deny-external.toml"],
               [".writfold/gates/commit-format.toml", ".writfold/gates/commit_format.sh", ".writfold/plans/change.toml", R + "deliveries/"]),
         steps(("Keep the exact text as a draft in the run.", shot("delivery", "deliver prepare", keep=[r"^delivery", r"next:"])),
               ("Run the mode&rsquo;s checks on it. Line 5 names a ticket, which the deny list keeps from outside readers.",
                shot("delivery", "deliver check", keep=[r"^delivery", r"check:", r"^failed", r"^ ", r"^\d"])),
               ("The agent rewords that line in the draft and checks again. The draft is ready.", shot("delivery", "deliver check", keep=[r"^delivery", r"check:"], nth=1)),
               ("Commit with the checked file, and say so.", shot("delivery", "git commit") + "\n" + shot("delivery", "deliver posted", keep=[r"posted:"])),
               ("The <code>commit</code> step owed this mode, so now it closes.", shot("delivery", "plan advance", keep=[r"commit \[done\]", r"tidy-up", r"^plan"]))),
         more(guide("delivery-modes", "the delivery guide"), lead="PR comments, Slack summaries, prose rules and your own modes"), "delivery"),
    part("ladder", "Your words, declared, asked in, and held",
         "The last step is to retire the worker the change replaced. harbor keeps an inventory in its own words: <code>harbor-api</code> depends on <code>harbor-worker</code>, which depends on <code>harbor-db</code>. Three of the files behind it: a kind, the lifecycle a service moves along, and a gate that is a query.",
         [file_panel(".writfold/vocabulary/kinds/service.toml", names=[
              ('is_a = "workload"', "the kind <code>kinds/workload.toml</code>", None),
              ('lifecycle = "service"', "<code>lifecycles/service.toml</code>", None)]),
          file_panel(".writfold/vocabulary/lifecycles/service.toml", names=[
              ('"gate:decommission"', "the gate <code>.writfold/gates/decommission.toml</code>, passed for the record that moves", None)]),
          file_panel(".writfold/gates/decommission.toml", names=[
              ("out:depends-on", "the relation <code>relations/depends-on.toml</code>", None),
              ("@record", "the record the gate is run for", None),
              ('"inventory/**"', "the asset and link records", None)])],
         where([".writfold/vocabulary/kinds/service.toml", ".writfold/vocabulary/lifecycles/service.toml", ".writfold/gates/decommission.toml"],
               [".writfold/vocabulary/kinds/workload.toml", ".writfold/vocabulary/kinds/database.toml", ".writfold/vocabulary/relations/depends-on.toml",
                "inventory/assets/harbor-api.json", "inventory/assets/harbor-worker.json", "inventory/assets/harbor-db.json", "inventory/relationships/", R + "gates/"]),
         steps(("Rung 1 and 2, the taxonomy and the ontology, refuse a record the declarations do not allow. A database cannot depend on a service.",
                shot("ladder", "record link depends-on harbor-db harbor-api")),
               ("Rung 3 asks in those words: every workload something depends on. Each row cites the declaration and the link that put it there; <code>path</code> gives the chain.",
                shot("ladder", "find --where 'is:workload") + "\n" + shot("ladder", "kb path", keep=[r"^hop"])),
               ("Rung 4, a guardrail. What may the worker do next, and what does that need?", shot("ladder", "vocab next", keep=[r"^step", r"needs:", r"next:"])),
               ("Retiring it is refused until the gate has passed for it, and the gate fails: its query finds a service still depending on the worker.",
                shot("ladder", "status harbor-worker --set retired") + "\n" + shot("ladder", "gate run decommission", head=1) + "\n"
                + shot("ladder", "out:depends-on=harbor-worker", keep=[r"^asset", r"via:"])),
               ),
         more(guide("ontology-ladder", "the ladder guide"), guide("vocabulary", "the vocabulary guide"), lead="Every file, key and query"), "ladder",
         figure=diagrams.ladder(),
         caption="The four rungs. Each one only withholds: a declaration takes admissions away and never makes one, and a word that cannot be told is <code>untyped</code>, never a misfit. Proved in Lean."),
    part("sessions", "Each agent session works in its own run",
         "The worker cannot retire until the new API is rolled out, so this run waits. Meanwhile a second agent session starts another task in the same clone. Each session&rsquo;s commits are judged against its own run. Nothing to set up: the plugin hands the session its ID (here it is set by hand).",
         [], "",
         steps(("A second session starts a run. It becomes current for that session, and for nobody else.",
                shot("sessions", "Rotate the signing key", keep=[r"^run"])),
               ("Two open runs. <code>!current</code> marks the one this session is in.", shot("sessions", "runs --open", keep=[r"^run"])),
               ("The first session&rsquo;s commit is still judged against its own run, whose gates are met.", shot("sessions", "guard status", keep=[r"^guard", r"session pointer"])),
               ("The second session&rsquo;s run has no plan yet, so it owes every gate in the repository.", shot("sessions", "guard status", keep=[r"^guard", r"session pointer"], nth=1)),
               ("Hand a run to a reviewer or a third session: make it current there too.", shot("sessions", "--here", keep=[r"^run", r"^plan", r"now the current run"]))),
         more(guide("hooks", "the hooks guide"), guide("adopting", "adopting Writfold in an existing workflow"), lead="Sessions, worktrees and hand-overs"), "sessions",
         figure=diagrams.sessions(),
         caption="How the current run is found. Which pointer decides is proved in Lean: a session with its own pointer reads the same whatever other sessions start, and a run that was closed is reported, never swapped for another session&rsquo;s."),
    part("store", "Disposable evidence, cited for good",
         "The agent timed a replay at both batch sizes. Numbers like these are worth citing and not worth curating. Keep them in a Git repository of their own and declare it once. A citation into it is judged at the commit it names, so tidying the store never makes evidence stale.",
         [file_panel(".writfold/stores/scratch.toml", names=[
              ('name = "scratch"', "the store&rsquo;s name in a citation: <code>scratch@COMMIT:PATH</code>", None),
              ("~/src/harbor-scratch", "where this machine keeps its clone", None)]),
          file_panel("~/src/harbor-scratch/replay/timing.txt", lang="md", source=STORY / "harbor-scratch" / "replay" / "timing.txt")],
         where([".writfold/stores/scratch.toml"], [R + "artifacts/", R + "checkpoint.md"]),
         steps(("See where this machine finds the store.", shot("stores", "kb repos", keep=[r"^repo", r"store:", r"resolved:"])),
               ("Commit the timing in the store, then record it on a checkpoint. Refused unless it would read fresh: committed, reachable, a file.",
                shot("stores", "rev-parse HEAD") + "\n" + shot("stores", "--artifact", keep=[r"^checkpoint", r"note:", r"artifact\(s\)"])),
               ("Later someone tidies the store and moves the file. The run&rsquo;s pointer is judged at the commit it names, and still reads fresh.",
                shot("stores", "mv replay archive") + "\n" + shot("stores", "kb resume", keep=[r"^artifact"]))),
         more(guide("stores", "the stores guide"), lead="Declaring a store and laying it out"), "stores",
         figure=diagrams.store(),
         caption="How a citation into a store is judged. The rule is proved in Lean: fresh exactly when the cited commit is still reachable and holds the cited bytes; a clone that is only behind is never read as a loss."),
    part("resume", "A checkpoint is a note for the next session",
         "Each run keeps its notes in one Markdown file. The next session, on any machine, reads the last ones instead of the whole history. This is the file as the run left it.",
         [file_panel(R + "checkpoint.md", lang="md", source=SHOTS / "checkpoint.md")],
         where([R + "checkpoint.md"], [R + "gates/", R + "plan/", R + "artifacts/", "inventory/relationships/", "inventory/assets/harbor-worker.json"]),
         steps(("Write a note into the run, then commit and push the run&rsquo;s files with everything else.",
                shot("checkpoints", "kb checkpoint", keep=[r"^checkpoint", r"note:"]) + "\n" + shot("checkpoints", "git push")),
               ("Days later, on another machine: clone, and ask for a brief. It lists every open run, each with its last checkpoint.", shot("checkpoints", "git clone") + "\n" + shot("checkpoints", "kb brief", keep=[r"^kb ", r"^run"])),
               ("Resume the run. It says where the plan stands, why it waited, and what the last note asked for. The store is not cloned here, so its pointer reads <code>unverifiable</code>, never fresh.",
                shot("checkpoints", "--here", keep=[r"^plan", r"^gate (unit|decommission)", r"^artifact", r"^checkpoint", r"note: Committed"])),
               ("The rollout is done. Drop the old link, record the new one, and the gate passes for the worker.",
                shot("checkpoints", "git rm") + "\n" + shot("checkpoints", "record link", head=1) + "\n" + shot("checkpoints", "gate run decommission", head=1)),
               ("So the worker retires, the last step closes, and the plan says how it finished: two of its steps were closed on a statement.",
                shot("checkpoints", "--set retired", head=1) + "\n" + shot("checkpoints", "plan advance", keep=[r"tidy-up", r"^plan"]))),
         more(guide("kb-layout", "the knowledge base layout"), lead="Every record and where it lives"), "checkpoints"),
])

# Who names whom: the words that tie the files together, for the overview.
LINKS = [
    (".writfold/plans/change.toml", "implement: unit", ".writfold/gates/unit.toml", "plans"),
    (".writfold/plans/change.toml", "commit: deliver:commit-message", ".writfold/deliveries/commit-message.toml", "delivery"),
    (".writfold/plans/required.toml", 'start = ["research"]', ".writfold/plans/research.toml", "policy"),
    (".writfold/plans/research.toml", "research: research", ".writfold/gates/research.toml", "policy"),
    (".claude/skills/review/SKILL.md", "writfold kb plan use review", ".writfold/plans/review.toml", "skills"),
    (".writfold/plans/review.toml", "findings: findings", ".writfold/gates/findings.toml", "skills"),
    (".writfold/guards/commit-needs-gates.toml", '"gates.met"', "every gate the run&rsquo;s plan names", "guards"),
    (".writfold/deliveries/commit-message.toml", '"commit-format"', ".writfold/gates/commit-format.toml", "delivery"),
    (".writfold/deliveries/commit-message.toml", '"references.denied"', ".writfold/deliveries/deny-external.toml", "delivery"),
    (".writfold/vocabulary/kinds/service.toml", 'lifecycle = "service"', ".writfold/vocabulary/lifecycles/service.toml", "ladder"),
    (".writfold/vocabulary/lifecycles/service.toml", '"gate:decommission"', ".writfold/gates/decommission.toml", "ladder"),
    (".writfold/gates/decommission.toml", "out:depends-on=@record", "the records under inventory/", "ladder"),
    (".writfold/stores/scratch.toml", 'name = "scratch"', "scratch@COMMIT:PATH on a checkpoint", "stores"),
]

def links_table():
    for src, word, _, _ in LINKS:
        if word not in (REPO / src).read_text(encoding="utf-8"):
            raise SystemExit(f"{src} does not contain {word!r}")
    rows = "".join(
        f'<tr><th scope="row"><code>{src}</code></th><td><code>{escape(word)}</code></td>'
        f'<td>{f"<code>{dst}</code>" if dst.startswith(".") else dst}</td><td><a href="{how_href(page)}">{dict((p[1], p[2]) for p in HOW_PAGES)[page]}</a></td></tr>'
        for src, word, dst, page in LINKS)
    return ('<table class="links"><thead><tr><th scope="col">This file</th><th scope="col">says</th>'
            f'<th scope="col">which names</th><th scope="col">Page</th></tr></thead><tbody>{rows}</tbody></table>')

# The run in one list: what each page adds, in rail order.
BEATS = [
    (None, "A run starts for the task, with a note."),
    ("gates", "The unit tests pass, and leave a receipt."),
    ("plans", "The run gets a plan: research, implement, commit, tidy up."),
    ("policy", "Research cannot be waived or skipped. The agent reads the note and says so."),
    ("skills", "The agent changes the code and loads the review skill, which adds two steps."),
    ("guards", "A commit is held: the edit made the test receipt stale. The tests run again."),
    ("delivery", "The commit message is checked, repaired and committed."),
    ("ladder", "Retiring the old worker is refused: the API still depends on it. The run waits."),
    ("sessions", "A second session starts another task and is judged on its own run."),
    ("stores", "The replay timing is kept in a store and cited from the run."),
    ("checkpoints", "A note, a push, a clone on another machine, and the run is finished there."),
]

# How it works is a set of pages under one rail, grouped by the problem each part solves
# (README, "Pages"). Each entry: (group, slug, rail label, section id in HOW, description).
# The overview is how.html; the others are how/<slug>.html, one section each.
HOW_PAGES = [
    ("Start", None, "Overview", "example", None),
    ("Run determinism", "gates", "Gates", "gates", "A gate is a check that leaves a receipt tied to the files it covers."),
    ("Run determinism", "plans", "Plans", "plan", "A plan is a graph of steps, spliced from templates and skills, each owing its gates."),
    ("Run determinism", "policy", "Policy", "policy", "Your policy says what counts: which outcomes meet a gate, and which steps cannot be skipped."),
    ("Run determinism", "skills", "Skills", "skill", "A Claude Code skill can add its own steps to the plan when it loads."),
    ("Run determinism", "guards", "Guard rules", "guard", "A guard rule holds a command such as git commit until the run&rsquo;s gates are met."),
    ("Run determinism", "delivery", "Delivery modes", "deliver", "A delivery mode checks a draft, such as a commit message, before you send it."),
    ("The ontology ladder", "ladder", "The four rungs", "ladder", "Your project&rsquo;s words declared, asked in and held, on a demo with real output."),
    ("Continuity", "sessions", "Sessions", "sessions", "Each agent session works in its own run, and a run can be handed to another session."),
    ("Continuity", "stores", "Attached stores", "store", "Disposable evidence kept in a store of its own, cited for good."),
    ("Continuity", "checkpoints", "Checkpoints", "resume", "A note for the next session, read back with resume."),
]

def how_rail(current):
    items, group = [], None
    for g, slug, label, _, _ in HOW_PAGES:
        if g != group:
            items.append(f'<span class="rail-group">{g}</span>')
            group = g
        here = ' class="active" aria-current="page"' if slug == current else ""
        items.append(f'<a{here} href="{how_href(slug)}">{label}</a>')
    # Open by default so the rail shows without JavaScript; rail.js folds it on narrow screens.
    return f'''<aside class="rail">
        <details class="rail-menu" open>
          <summary>How it works <span aria-hidden="true">↕</span></summary>
          <nav aria-label="How it works">{"".join(items)}</nav>
        </details>
      </aside>'''

def how_turn(current):
    '''Previous and next page, in rail order.'''
    slugs = [p[1] for p in HOW_PAGES]
    i = slugs.index(current)
    def link(j, rel):
        if not 0 <= j < len(HOW_PAGES):
            return "<span></span>"
        _, slug, label, _, _ = HOW_PAGES[j]
        word, arrow = ("Previous", "← ") if rel == "prev" else ("Next", "")
        tail = "" if rel == "prev" else " →"
        return f'<a class="turn-{rel}" rel="{rel}" href="{how_href(slug)}"><small>{word}</small>{arrow}{label}{tail}</a>'
    return f'<nav class="turn" aria-label="Previous and next page">{link(i - 1, "prev")}{link(i + 1, "next")}</nav>'

def how_shell(current, body):
    return f'''  <div class="docs wrap wide">
      {how_rail(current)}
      <main id="main" class="docs-main" tabindex="-1">
{body}
        {how_turn(current)}
      </main>
    </div>
    <script src="/assets/rail.js" defer></script>
'''

def as_page(sid, html):
    '''A HOW section as the page's own: its title becomes the h1.'''
    html = html.replace(f'<h2 id="{sid}-title">', f'<h1 class="page-title" id="{sid}-title">', 1)
    head, _, tail = html.partition("</h2>")
    return head + "</h1>" + tail

SECTIONS = {}
for chunk in re.split(r"(?=\n    <section id=)", HOW):
    m = re.match(r'\n    <section id="([^"]+)"', chunk)
    if m:
        SECTIONS[m.group(1)] = chunk.replace('class="section"', 'class="section doc-section"', 1)

# Addresses on the single page this set replaced (how.html#ladder and the like) still land.
OLD_ANCHORS = {sid: how_href(slug) for _, slug, _, sid, _ in HOW_PAGES[1:]}
REDIRECT = ('<script>(function(){var m=' + json.dumps(OLD_ANCHORS)
            + ';var t=m[location.hash.slice(1)];if(t)location.replace(t);})();</script>')

def build_how():
    groups = {}
    for g, slug, label, _, desc in HOW_PAGES[1:]:
        groups.setdefault(g, []).append(row(how_href(slug), label, desc))
    parts = "".join(f'<h3 class="subhead">{g}</h3><div class="doc-links">{"".join(rows)}</div>' for g, rows in groups.items())
    beats = "".join(
        f'<li><a href="{how_href(slug)}{"#run" if slug is None else ""}">{dict((p[1], p[2]) for p in HOW_PAGES)[slug] if slug else "Start"}</a> <span>{text}</span></li>'
        for slug, text in BEATS)
    overview = f'''        {REDIRECT}
        <p class="doc-eyebrow">How it works</p>
        <h1 class="page-title" id="how-title">One repository.<br><span>One run.</span></h1>
        <p class="lede">You describe your checks, plans and rules in small files, kept in Git. The agent runs a few commands against them. These pages follow one task through one demo repository, <code>harbor</code>: make the billing API write its ledger in batches, then retire the worker that used to do it. Each page explains one kind of file and takes the same run one step further.</p>
        <section id="repository" class="section doc-section" aria-labelledby="repository-title">
          <div class="section-heading"><h2 id="repository-title">The repository</h2><p>A small service with its policy beside the code. You write the files under <code>.writfold/</code> and <code>.claude/</code>. Writfold writes the records under <code>inventory/</code> and <code>runs/</code>. Each file links to the page that explains it.</p></div>
          <figure class="where whole"><figcaption><span class="chip chip-parts">Real files</span> Every file is shown in full on its page, and <code>writfold kb lint</code> reads them clean.</figcaption>{tree()}</figure>
        </section>
        <section id="names" class="section doc-section" aria-labelledby="names-title">
          <div class="section-heading"><h2 id="names-title">How the files fit together</h2><p>A file names another with a plain word: a step names its gate, a rule names what must be met. These are all the names in <code>harbor</code>.</p></div>
          {links_table()}
        </section>
        <section id="run" class="section doc-section" aria-labelledby="run-title">
          <div class="section-heading"><h2 id="run-title">The run, start to finish</h2><p>One run, <em>Batch ledger writes</em>, in the order of the pages. The output on every page is real and trimmed: <code>…</code> stands for a run ID, a path or lines left out.</p></div>
          <ol class="beats">{beats}</ol>
          {steps(("It starts with one command: a run, and a note for whoever picks it up.", shot("overview", "checkpoint --new-run", keep=[r"^run", r"^checkpoint", r"note:"])),
                 ("It stops on one machine and resumes on another, with the plan step, the gate that held it and the last note.", shot("checkpoints", "git clone") + chr(10) + shot("checkpoints", "--here", keep=[r"^run", r"^plan", r"^gate decommission", r"^checkpoint", r"note: Committed"])),
                 ("It ends when the last step closes.", shot("checkpoints", "plan advance", keep=[r"^plan"])))}
        </section>
        <section id="parts" class="section doc-section" aria-labelledby="parts-title">
          <div class="section-heading"><h2 id="parts-title">The parts</h2><p>Grouped by the problem each one solves. <a href="/#try">Install the preview</a>, read the <a href="{GUIDE}README.md">guides</a>, or see <a href="/#preview">the release notes and what is planned</a>.</p></div>
          {parts}
        </section>'''
    page("how.html", "How it works — Writfold",
         "How Writfold works, shown on one demo repository and one run carried through every page: run determinism (gates, plans, policy, skills, guard rules, delivery modes), the ontology ladder, and continuity (sessions, stores, checkpoints).",
         "/how.html", how_shell(None, overview))
    (SITE / "how").mkdir(exist_ok=True)
    for g, slug, label, sid, desc in HOW_PAGES[1:]:
        body = f'        <p class="doc-eyebrow">How it works / {g}</p>' + as_page(sid, SECTIONS[sid])
        page(f"how/{slug}.html", f"{label} — How it works — Writfold", desc, "/how.html", how_shell(slug, body))

def row(href, title, text):
    return f'<a href="{href}"><span><strong>{title}</strong><small>{text}</small></span><span aria-hidden="true">→</span></a>'

build_how()

# ---------------------------------------------------------------- 404 and redirects
page("404.html", "Page not found — Writfold", "This page is not part of writfold.dev.", None,
     '''  <main id="main" class="wrap error-page" tabindex="-1"><p class="eyebrow">404 / Page not found</p><h1>This page isn't in the record.</h1><p>The address may have changed, or the page may never have existed.</p><div class="actions"><a class="button" href="/">Back to the overview</a><a href="/how.html">How it works</a></div></main>
''')
STUBS = {"earlier.html": ("/", "the overview"), "status.html": ("/#preview", "the release status"),
         **{name: ("/how.html", "How it works") for name in
            ("docs.html", "glossary.html", "tuft.html", "splicery.html", "weft.html")}}
for name, (to, label) in STUBS.items():
    (SITE / name).write_text(f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="dark light">
  <title>Moved — Writfold</title>
  <meta name="robots" content="noindex">
  <meta http-equiv="refresh" content="0; url={to}">
  <link rel="canonical" href="https://writfold.dev{to.split('#')[0]}">
  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="/assets/site.css">
</head>
<body>
  <main id="main" class="wrap error-page"><p>This page moved to <a href="{to}">{label}</a>.</p></main>
</body>
</html>
''', encoding="utf-8")
print("built")
