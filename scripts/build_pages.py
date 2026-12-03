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
NAV = [("/", "Overview"), ("/how.html", "How it works"), ("/status.html", "Status")]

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
      <a href="/how.html">How it works</a><a href="/status.html">Status</a><a href="/LICENSE.txt">MIT license</a><a href="https://github.com/writfold-dev/writfold">GitHub</a><a href="https://github.com/writfold-dev/writfold-dev.github.io">Website source</a>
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
        <div class="capability"><h2>Improve</h2><p>A run can end with a recorded reflection and up to three cited proposals for you to accept or drop. That is feedback through records you review: no model is trained, and reuse of past lessons is <a href="/status.html#in-progress">in progress</a>, not claimed.</p></div>
      </div>
      <div class="hero-install">
        {copy_line(ONE_LINER, "Install command")}
        <p class="fine-print">Prints its plan first; asks before touching <code>~/.claude</code>. <a href="#try">What it does <span aria-hidden="true">→</span></a></p>
      </div>
      <p class="maturity"><span class="badge badge-today">Preview</span> <span><a href="{REL}">{VERSION}</a>, {RELEASED}. Linux x86_64 or WSL2. <a href="/how.html">How it works</a> · <a href="/status.html">Status</a></span></p>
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
      <figure class="example"><figcaption><span class="chip chip-today">Captured</span> <code>writfold watch</code> on a demo project.</figcaption>{frame("home")}</figure>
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
      <p class="boundary">Pre-release, for one person and their agents: formats and commands may still change. Setup is in the <a href="https://github.com/writfold-dev/writfold#readme">README</a>; see <a href="/status.html#today">what runs today</a> and <a href="/status.html#next">what is next</a>.</p>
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
          <div class="section-heading"><h2 id="parts-title">The parts</h2><p>Grouped by the problem each one solves. <a href="/#try">Install the preview</a>, read the <a href="{GUIDE}README.md">guides</a>, or see <a href="/status.html">what runs today and what is next</a>.</p></div>
          {parts}
        </section>'''
    page("how.html", "How it works — Writfold",
         "How Writfold works, shown on one demo repository and one run carried through every page: run determinism (gates, plans, policy, skills, guard rules, delivery modes), the ontology ladder, and continuity (sessions, stores, checkpoints).",
         "/how.html", how_shell(None, overview))
    (SITE / "how").mkdir(exist_ok=True)
    for g, slug, label, sid, desc in HOW_PAGES[1:]:
        body = f'        <p class="doc-eyebrow">How it works / {g}</p>' + as_page(sid, SECTIONS[sid])
        page(f"how/{slug}.html", f"{label} — How it works — Writfold", desc, "/how.html", how_shell(slug, body))

# ---------------------------------------------------------------- status
README = "https://github.com/writfold-dev/writfold#readme"
def row(href, title, text):
    return f'<a href="{href}"><span><strong>{title}</strong><small>{text}</small></span><span aria-hidden="true">→</span></a>'
# The one list of what runs; the overview and How it works link here.
TODAY = "".join([
    row(GUIDE + "kb-layout.md", "Questions with sourced answers", "<code>brief | context | why | status | find | match | impact | uses | timeline | resume | runs | repos</code>. Every row names its source"),
    row(GUIDE + "hooks.md#the-current-run-per-session-and-per-work-tree", "Several agent sessions at once", "Each session and each work tree has its own current run, so two agents on one machine never judge each other&rsquo;s commits. <code>resume &lt;run&gt; --here</code> hands a run to a reviewer or a second session, and <code>resume --packet</code> gives a fresh session what it must not miss within a token budget, saying when something required did not fit; <code>find --each</code> answers several lookups in one call, <code>find --limit N</code> stops after an exact ID, a record&rsquo;s <code>aliases</code> are names <code>find</code> answers, and <code>find --context project=P</code> puts P&rsquo;s names first and shows a strong hit&rsquo;s links"),
    row(GUIDE + "feeding-back.md", "Writing records", "<code>checkpoint</code>, <code>record</code>, <code>status --set</code>, <code>cite make</code>, <code>observe</code>. <code>propose</code> queues a record until you accept or drop it"),
    row(GUIDE + "validation.md", "Citations that say when they moved", "<code>stale</code> reports each citation as fresh, moved, changed or gone. <code>check</code> adds the index, gates, plan and guard rules in one summary"),
    row(GUIDE + "stores.md", "Attached stores", "A Git repository of probes, reproducers and review notes, declared once and found on every machine. Citations into it are judged at the commit they name, so tidying it never makes evidence stale. <code>checkpoint --artifact</code> records what a run made there; <code>resume</code> shows each with its standing. A store directory that names a record in its README is listed by <code>context</code> and <code>uses</code>, and <code>observe --snapshot</code> keeps the bytes an agent looked at. A store can let its pinned verdicts be recorded (<code>recorded_max_age</code>), so a clone without it reads them instead of &ldquo;unverifiable&rdquo;"),
    row(GUIDE + "gates.md", "Gates", "<code>gate run | status | verify | lines | attest | waive | cover</code>. Receipts tied to exact bytes; a timeout or crash is never a pass. A gate can keep the report its checker wrote with its receipt (<code>retain</code>), and a clone without that report never reads the gate as met A scope can name paths in another repository (<code>repo:docs/adr/**</code>), and a gate about outside state can age (<code>ages_as</code>)"),
    row(GUIDE + "gates.md#which-item-the-evidence-was-for-built-in-v060-dev9", "Evidence that answers its item", "A checklist item can require evidence of its own (<code>own_evidence</code>) or from named gates (<code>evidence_from</code>); <code>gate status</code> notes a look made for another item and evidence shared across items. A look that found nothing ages and can pin what it searched"),
    row(GUIDE + "ontology-ladder.md", "The ontology ladder", "Kinds, relations and lifecycles declared in <code>.writfold/vocabulary/</code>; reads flag what does not fit and writes refuse it; <code>find --where</code>, <code>path</code> and <code>vocab next</code> ask in those words; a query or a lifecycle edge can be a gate"),
    row(GUIDE + "run-graph.md", "Plans", "<code>plan set | use | status | advance | skip | repin</code>. Templates, skills that add steps, steps you require in every plan, and a recorded way to adopt a gate edited mid-run"),
    row(GUIDE + "policy.md", "Your policy", "A gate&rsquo;s <code>accept</code> says which outcomes meet it; a checklist says which items may be <code>not-applicable</code> or <code>none-found</code>; a required step can be <code>unskippable</code>. Each run pins the policy it started under and says when it moved. <code>init</code> starts a knowledge base; <code>policy</code> shows the policy"),
    row(GUIDE + "hooks.md#guard-rules", "Guard rules", "A rule denies or asks about a command or tool until the run&rsquo;s gates are met; a Stop rule can hold the end of a turn a stated number of times. <code>guard check</code> gives the same decision to any harness or wrapper, and a declared posture says what a call the guard cannot decide gets. A guard, not a lock"),
    row(GUIDE + "run-graph.md#a-delivery-as-a-steps-gate", "A draft as a step&rsquo;s gate", "A step that owes <code>deliver:&lt;mode&gt;</code> advances only once a draft of that mode is ready: every check met"),
    row(GUIDE + "delivery-modes.md", "Delivery drafts", "<code>deliver prepare | check | status | payload | posted | withdraw</code>. PR comments, Slack summaries, commit messages and your own modes, checked before posting, including prose rules you keep as data and a check that every paragraph is cited or tagged; the guard holds the posting command until the exact text is ready, and under a policy says what an unlisted outbound call gets. Nothing is sent"),
    row(GUIDE + "errors.md", "Errors that point at the line", "Every file you write reports the file, line and column, the line itself and a suggested fix. <code>kb lint</code> checks them all, for CI"),
    row(GUIDE + "checkers.md", "External checkers", "Programs on your <code>PATH</code> that <code>kb stale</code> asks about citation kinds Git cannot check. <code>--record</code> writes their answers to tracked files for you to commit, so a clone without the checker can read them"),
    row(GUIDE + "hooks.md", "Claude Code plugin", "The brief, the current run&rsquo;s handover packet and the plan position at session start, and the plan position after compaction, with the records the branch, the run&rsquo;s task and the repository name and the project the session is in; what did not fit is said, never dropped silently; checkpoint drafts, and two skills"),
    row(GUIDE + "agents.md", "Agent profiles and bound reports", "Tool, skill and agent profiles as files; <code>agent prepare</code> packages a worker&rsquo;s task, and its report counts only when bound to that invocation. A research scope keeps its manifest and generates review units covered by those reports"),
    row(GUIDE + "receiver.md", "Receiving work", "A pre-receive hook that runs your policy&rsquo;s gates on a push and lands it only when <code>handoff check</code> accepts. A Claude Code adapter runs a prepared package and delivers the report"),
    row(GUIDE + "delivery-modes.md#documents-and-vale", "Documents and Vale", "A delivery can be a document checked with your own Vale styles, the release pinned and every style file bound; a missing Vale or a config that matches nothing is <code>unknown</code>, never a pass"),
    row(GUIDE + "validation.md", "Fork clones", "A citation is judged at the remote that names the cited repository, chosen by a proved rule; a clone that cannot say which reads <code>unverifiable</code>, never <code>gone</code>"),
    row(GUIDE + "watch.md", "<code>writfold watch</code>", "A read-only terminal view of the run&rsquo;s plan, gates and guard rules, and of the project&rsquo;s decisions, tracker and stale citations"),
])
def step(title, text, chip):
    cls = {"Done": "chip-today", "Next": "chip-progress", "Planned": "chip-planned", "Not planned": "chip-parts"}[chip]
    return f'<li><div><h3>{title}</h3><p>{text} <span class="chip {cls}">{chip}</span></p></div></li>'
ROAD = "".join([
    step("Questions, records and citations", "The read and write commands, pinned citations, external checkers and the Claude Code plugin.", "Done"),
    step("Gates and delivery drafts", "Receipts tied to exact bytes, statements, checklists and checked drafts.", "Done"),
    step("Plans and guard rules", "Plan templates, skills that add steps, required steps and guard rules.", "Done"),
    step("<code>writfold watch</code>", "The plan and the project&rsquo;s records in one terminal view.", "Done"),
    step("A delivery mode as a step&rsquo;s gate", "A plan step that owes a checked draft.", "Done"),
    step("Your policy", "Which outcomes meet a gate, steps that cannot be skipped, policy pinned per run, and a plan that says how it finished.", "Done"),
    step("Delivery modes for agents", "A mode says which checks may be waived; the guard reads the exact text being posted; citations are stripped from outward text; posts are recorded.", "Done"),
    step("Re-pinning", "<code>plan repin</code> to accept an edited policy mid-run, on the record.", "Done"),
    step("Several agent sessions at once", "A current run per session and per work tree, and hand-overs with <code>resume --here</code>.", "Done"),
    step("Attached stores", "A companion repository of evidence, declared once and cited at its pinned commit.", "Done"),
    step("Run artifacts", "<code>checkpoint --artifact</code>: a run keeps pinned pointers to what it made in a store, shown by <code>resume</code>.", "Done"),
    step("Evidence that answers its item", "Checklist items that need their own evidence, gates that age, scopes across repositories, and looks that found nothing pinned to what they searched. Proved in Lean.", "Done"),
    step("Stores that point back", "A store directory names the record it serves, and <code>kb context</code> and <code>kb uses</code> list it.", "Done"),
    step("Snapshots of a look", "<code>observe --snapshot</code> keeps the bytes an agent saw in a store, so a record shows what it relied on. Proved in Lean.", "Done"),
    step("Stemming and exact lookups", "<code>find</code> stems English words, stops after an exact ID under <code>--limit</code>, and session start shows the records the branch names. Which hits become rows is proved in Lean.", "Done"),
    step("Store evidence on another machine", "A committed record of pinned store verdicts, so a clone without the store can still read them. Proved in Lean.", "Done"),
    step("Aliases", "A Markdown record lists the other names people call it; <code>find</code> answers them and a reference to one links to the record.", "Done"),
    step("The same warning on every clone", "<code>brief</code>, <code>context</code>, <code>why</code> and session start show a committed checker verdict as the gates do, before any local check.", "Done"),
    step("Help for each command", "<code>writfold kb &lt;verb&gt; --help</code>, suggestions for a mistyped verb or flag, and <code>--color</code>.", "Done"),
    step("Gate checks a receiver can trust", "An unreadable gate directory is never read as empty, and <code>handoff check</code> judges the gates an operator requires on the candidate, whatever the agent&rsquo;s plan said. Proved in Lean.", "Done"),
    step("Large knowledge bases", "Rebuild and verification in constant memory, refreshes that rewrite only the links an edit affects, and graph answers that read a bounded number of links. Proved in Lean; the index repair is model-checked.", "Done"),
    step("Loops", "A plan step repeats a template until its gates pass: a script, a checklist, a reviewer&rsquo;s word or a count, with a required cap. <code>plan again</code> records each round; running out is never shown as passing, and a Stop rule can go quiet on a spent loop. Proved in Lean and model-checked.", "Done"),
    step("Asset catalogs", "A project&rsquo;s JSON inventory becomes a reviewable Git patch of ordinary asset records; incomplete or conflicting input never patches. Proved in Lean.", "Done"),
    step("Retained gate evidence", "A gate keeps the report its checker wrote, committed with the run and bound to the receipt; missing or edited evidence never passes. Proved in Lean.", "Done"),
    step("An optional Plyrune check", "An external checker as an ordinary gate, through a small wrapper; nothing needs Plyrune unless you configure it. Exercised on stand-in reports: Plyrune is unreleased, and checking report fields waits for the agreed profile.", "Done"),
    step("The handover packet", "<code>resume --packet</code>: required rows first, cut to a budget, complete only when nothing required was cut. Proved in Lean.", "Done"),
    step("Prose rules for drafts", "Phrase and pattern rules kept as data in the repository; advice is shown and recorded and never decides, a blocking match fails, and an empty rule set is never a pass. A script check&rsquo;s findings are kept as advice when it passes. Proved in Lean.", "Done"),
    step("Documents and Vale", "A delivery mode runs your own Vale styles on a document, pinned and bound, tested against the real Vale. Proved in Lean.", "Done"),
    step("Agent profiles and bound reports", "Profiles as files, packaged worker tasks, reports that count only for the invocation they answer, research scopes with generated review units, a Claude Code adapter and a receiver hook. Proved in Lean.", "Done"),
    step("Fork clones judged at the cited repository", "Which commit a citation is judged at is a proved rule, not <code>origin</code>; a clone that cannot say is <code>unverifiable</code>. Proved in Lean.", "Done"),
    step("The calculus in Lean", "The words of a judgment and the rule that &ldquo;complete&rdquo; needs the whole universe, stated once in Lean; next, every kernel shown to implement them.", "Done"),
    step("The laws, linked", "Each law of the calculus listed on one generated page; kernels shown to implement them, and a gate step that refuses an unlinked new kernel. The rest of the kernels are being linked.", "Done"),
    step("Every file of a run accounted for", "<code>resume</code> and the handover packet count the files no Writfold reader takes and never say complete while any remain.", "Done"),
    step("Declared repositories and partial clones", "A knowledge base names each cited repository&rsquo;s URL and branch, so a fork never stands in for it; blobless clones are decided by blob identity, offline. Proved in Lean.", "Done"),
    step("Every kernel linked to the calculus", "Every proved function shown to implement a law of the calculus or declared out with a reason; both gates refuse a remainder.", "Done"),
    step("A guard any harness can ask", "<code>kb guard check</code> for any agent harness through a binding file, a declared posture for what a call the guard cannot decide gets, and a Stop rule that blocks a stated number of times. Proved in Lean.", "Done"),
    step("A register of universal words", "Every word that claims all, none or change is listed with what it is about, what was looked at, where the rest is printed and its theorem; convention literals such as <code>origin</code> are refused outside named resolvers.", "Done"),
    step("Outbound calls nobody listed", "Under a policy the delivery guard classifies every command and tool call: routed, local, opaque or unclassified, and an unclassified one passes, is logged, asks or is denied. Proved in Lean.", "Done"),
    step("Claims inside text", "A minimum number of citations, and a check that every paragraph of a draft is cited or tagged as inferred or open. Proved in Lean. A reviewer can excuse a paragraph that makes no claim, and editing it undoes the excuse.", "Done"),
    step("Lookups that know the project", "<code>find --context project=P</code> lists that project&rsquo;s records first among name matches, never adding or dropping one, and shows an exact hit&rsquo;s links; session start names the project and injects the run&rsquo;s handover packet. Proved in Lean.", "Done"),
    step("A check that never ran is never a pass", "A gate command with shell syntax (<code>&amp;&amp;</code>, <code>||</code>, a leading <code>!</code>) is refused where it is defined, since no shell reads it and the program would have taken it as an argument. Proved in Lean.", "Done"),
    step("Rules about what already happened", "A guard rule can require that the harness reported something earlier in the session, since the context was last cut and by the same agent: a KB lookup before a broad search, a skill loaded before an edit. A ledger it cannot read in full never says no. Proved in Lean and model-checked.", "Done"),
    step("No silent remainder on the read side", "<code>stale</code>, <code>index status</code> and <code>impact --manifest</code> count what they could not read instead of leaving it out, and a table says which verbs write tracked files, held by a test that runs every read verb on a clone. Proved in Lean where a decision changed.", "Done"),
    step("Who may answer a checklist", "A checklist names the kinds of evidence that can cover its items (a gate&rsquo;s receipt, a citation, a worker&rsquo;s report, a recorded look, a statement), can ask every item for evidence of its own, and can require a named agent profile&rsquo;s report. An owed item&rsquo;s next step proposes only references that answer it. Guard rules can require a read of a file as it is now, a spawn of an agent type or a tool call, and can apply to some agent types only. Proved in Lean.", "Done"),
    step("Unresolved is not no", "An exit status that means the check did not run reads unknown, never failed; a cited file that is not in this clone reads not here, never moved; an unreadable filing can be set aside on the record so it stops holding the run&rsquo;s gates. Proved in Lean.", "Done"),
    step("Runs opened once, closed on the record, published", "A run can carry a key, so retrying a start continues the open run instead of opening another. A policy can say what a close needs; an unfinished run can still be closed, with a reason, on the record. Session start says what this machine holds that no other has, and a stop rule can require it pushed. Proved in Lean and model-checked.", "Done"),
    step("Guard rules, second round", "A rule that always asks, so approval by a person is a guard rule; rules for declared repositories only; a spawn of a reviewer that waits until its invocation is prepared; closing idle runs that close clean in one reviewed step. Recipes for a gate that asks a model and for checking the labels of a diagram.", "Done"),
    step("State changes proved", "A law for state changes, proved in Lean: a change off its table is refused, a change taken only by the way past is never clean, nothing leaves a final state, and a plan&rsquo;s current step never moves back. The decision table, a step&rsquo;s close and the plan&rsquo;s current step are linked to it. Every required theorem is now in the exported proof record.", "Done"),
    step("Runs reopened on the record", "A run&rsquo;s state and its changes are proved kernels: a closed run reopens only with a note, keeps its close, and never reopens while another open run holds its key; a sidecar that cannot be read reads other, never open. The ways past a guard are data: each judged rule names who may set it aside and with which command, and two recipes turn the person-only ones into rules.", "Done"),
    step("A team&rsquo;s own vocabulary", "Asset kinds, relations and lifecycles declared in TOML under <code>.writfold/vocabulary/</code>. Reads flag a record that does not fit, writes refuse it, and a state changes only along its declared lifecycle, a listed exception only with a note. With no vocabulary nothing changes. The rules are proved in Lean: silence is free, an unread declaration never condemns, and every table a file can hold is a lifecycle.", "Done"),
    step("Subkinds, typed fields and namespaces", "<code>is_a</code>, <code>[field.&lt;key&gt;]</code> with types, bounds and allowed values, and namespaces by subdirectory, with vocabulary mistakes reported at the line where they were made.", "Done"),
    step("Counted relations", "Exactly one owner per service, at most one, or at least one: flagged on reads and refused at <code>record link</code>.", "Done"),
    step("Gated lifecycle steps", "Retiring a service only with a current gate receipt for that service: <code>[needs]</code> on a lifecycle and <code>gate run --record</code>.", "Done"),
    step("The knowledge base in ontology terms", "Queries by kind, field, state and relation, paths between records, what a record may do next, and citations of vocabulary entries.", "Done"),
    step("Gates stated as queries, and lifecycle invariants", "A gate that passes only when a query finds none (or some), about the record it is run for; rules a team declares on a lifecycle, checked with the path that breaks them.", "Done"),
    step("Premise pins", "A plan step names the knowledge base records it relies on; a done step whose premise changed reads stale, naming the record. Proved in Lean.", "Done"),
    step("A standard reading of the vocabulary", "<code>kb export</code> writes the kinds, fields and relations as RDFS and SHACL Core, with a list of what they cannot carry.", "Done"),
    step("Premises on gates", "A gate names the records its check is about; its receipt records their revisions and reads stale once one moves. Proved in Lean, model-checked in TLA+.", "Done"),
    step("Adopting a moved premise", "Accept a changed record for one done step on the record, with a reason, without rewriting the completion or passing a gate. Proved in Lean.", "Done"),
    step("Answers as of a commit", "<code>--at COMMIT</code> on the read verbs answers from the knowledge base as it was at that commit. Proved in Lean.", "Done"),
    step("Links from commit trailers", "<code>status</code>, <code>why</code> and <code>uses</code> show the tracker items commit trailers name, and say when the history read was incomplete. Proved in Lean.", "Done"),
    step("Aliases from a missed lookup", "Report the record a phrase should have found; a reviewed proposal adds the phrase to its aliases. Proved in Lean.", "Done"),
    step("Pages past the work limit", "Resumable pages over a large graph answer.", "Planned"),
    step("Lessons in the handover", "An accepted lesson, scoped to a project, shown to a fresh session with its source and freshness.", "Planned"),
    step("Revising a plan mid-run", "Replace the rest of a run&rsquo;s route without dropping a required step or gate.", "Planned"),
    step("Comparing loop rounds", "Say whether a round checked the same thing with the same result as the last one.", "Planned"),
    step("Citations as links", "Posted text with each citation rendered as a pinned link, instead of removed.", "Planned"),
    step("Finding records by what people call them", "Acronyms, kind words and typos in the body.", "Planned"),
    step("Access control and signing", "Writfold stays a tool for one person and their agents.", "Not planned"),
])
ISSUES = "https://github.com/writfold-dev/writfold/issues/"
def wip(n, title, text, built=False):
    note = " <em>Built and tested; waiting on the release gates.</em>" if built else ""
    return step(f'{title} <a href="{ISSUES}{n}">#{n}</a>', text + note, "Next")
# Being built for the next preview. A row moves to the roadmap as Done, and to the list
# above, only once its commit is on main with gate receipts.
WIP = ""
IN_PROGRESS = (f'''    <section id="in-progress" class="section" aria-labelledby="in-progress-title">
      <div class="section-heading"><p class="eyebrow">In progress</p><h2 id="in-progress-title">Being built for the next preview</h2><p>Not in any release yet. Each row links to its issue and moves to the roadmap as Done only once it is on <code>main</code> and gated.</p></div>
      <ol class="workflow">{WIP}</ol>
    </section>
''' if WIP else "")
def rel(version):
    return f'Preview <a href="{RELEASES}tag/{version}">{version}</a>'
LOG = "".join(f"<li><time>{d}</time><p>{t}</p></li>" for d, t in [
    ("3 Dec 2026", f'{rel(VERSION)}: a missed lookup becomes an alias. When <code>find</code> does not show the record you meant, <code>propose alias TARGET --phrase P</code> queues a local proposal to add the phrase to that record&rsquo;s aliases, only if the record is outside the first five rows and the phrase names no other record; accepting it re-checks both and that the record is unchanged. When a proposal is offered and when it is applied are proved in Lean. And <code>gate cover --from</code> and <code>gate status</code> over a run of 2,016 units went from minutes to 19 s and under 1 s.'),
    ("3 Dec 2026", f'{rel("v0.6.0-dev.62")}: links from commit trailers. <code>status</code> of a record now lists each tracker item that a <code>Refs</code> or <code>Closes</code> trailer names on a commit behind it, and says <code>tracker=unknown</code> instead of <em>none</em> when the history it read was shallow, cut short or unreadable; that rule is proved in Lean. <code>why</code> shows the items beside each decision, and <code>uses \'#31\'</code> lists the commits that name an item. Links learned from history never count as records.'),
    ("3 Dec 2026", f'{rel("v0.6.0-dev.61")}: answers as of a commit. <code>brief</code>, <code>context</code>, <code>why</code>, <code>find</code>, <code>status</code>, <code>impact</code>, <code>path</code> and <code>uses</code> take <code>--at COMMIT</code> and answer from the knowledge base as it was at that commit, read from Git&rsquo;s objects; which records an answer as of a commit reads is proved in Lean. An unknown commit, or one before the knowledge base existed, is refused. Answers without <code>--at</code> are unchanged.'),
    ("3 Dec 2026", f'{rel("v0.6.0-dev.60")}: a fix where the two readers still disagreed. A link written from an asset&rsquo;s other name (an alias or locator) counted for <code>vocab check</code> but was missed by <code>find --where out:</code>. Now one proved reader resolves a link&rsquo;s end for both, and a name two assets answer to is undecided for each instead of guessed. A new developer harness generates knowledge bases and checks the binary&rsquo;s answers against the Lean model record by record: over a thousand of them it finds this fault on the previous release and nothing on this one.'),
    ("3 Dec 2026", f'{rel("v0.6.0-dev.59")}: a brief that shows every open run. <code>brief</code> now lists the other open runs after the newest, up to five, and counts the rest with a pointer to <code>runs --open</code>; how many it shows and leaves out is proved in Lean. At the root of a repository that is its own knowledge base, the brief is headed as KB-wide instead of by a project. <code>stale</code> says which citations it checked and found fresh, not only the count. The tour&rsquo;s <a href="how/checkpoints.html">Checkpoints</a> page now resumes with <code>brief</code>.'),
    ("3 Dec 2026", f'{rel("v0.6.0-dev.58")}: adopting a moved premise. When a record a done step relied on has changed and the work still stands, <code>plan repin --step S --premise ID --revision REV --reason &hellip; --by &hellip;</code> says so on the record: one premise of one step, at the exact revision you name, never &ldquo;the latest&rdquo;. The original completion and its receipts stay byte for byte; <code>plan status</code> shows the premise as <code>[adopted]</code> with who and why, and a gate that no longer holds stays stale until it is run again. Plain <code>plan repin</code> is unchanged. The knowledge journey now replays the whole path, from declared words to an adopted premise and a fresh check, on the release binary.'),
    ("3 Dec 2026", f'{rel("v0.6.0-dev.57")}: premises on gates. A gate can name the knowledge-base records its check is about (<code>premises = ["HBR-7"]</code>). Its receipt records each record&rsquo;s exact revision, and the receipt reads <code>stale</code> once a premise moves or stops resolving, in every reader: gate status, plan status, guards, lifecycle edges. A premise that does not resolve stops the run before the checker starts; one that changes during the run makes the result <code>unknown</code>. Writfold does not claim the checker read the record, only that it had these bytes before and after the check. Gates without premises decide exactly as before. Proved in Lean and model-checked in TLA+.'),
    ("3 Dec 2026", f'{rel("v0.6.0-dev.56")}: the vocabulary&rsquo;s own rules are now proved. The checks between vocabulary files (a missing parent, lifecycle or end, a loop of <code>is_a</code>, bounds the wrong way round, a lifecycle conflict along a chain) are made by a checker proved in Lean to find exactly the faults the written rule names. Diagnostics are unchanged except one fix: a kind now conflicts with every kind above it that names another lifecycle, not just the nearest. <code>vocab check --json</code> says <code>well_formed</code>, and a vocabulary that did not read is never well-formed. The TOML the files use is checked against Python&rsquo;s own TOML parser on every gate.'),
    ("2 Dec 2026", f'{rel("v0.6.0-dev.55")}: one meaning for each word. An audit found <code>vocab check</code> and <code>find --where</code> reading the same record three different ways, so a guardrail could pass a record the vocabulary calls a misfit. Now <code>out:</code> and <code>in:</code> count live links only, <code>has:</code> treats an empty list or a bare object as missing, as <code>required</code> does, and <code>fit:</code> includes the relation counts. Each word is defined once in Lean, with theorems that the two readers agree. A gate that passed on a closed link now fails; that is the fix.'),
    ("2 Dec 2026", f'{rel("v0.6.0-dev.54")}: a standard reading of the vocabulary. <code>kb export</code> writes the kinds, fields and relations as RDFS and SHACL Core (<code>--shapes</code>), the records as an RDF graph that keeps each link&rsquo;s own record beside the direct edge (<code>--graph</code>), and a manifest of what it left out: lifecycle changes, gates, invariants, citations and the query language (<code>--manifest</code>). An export with anything unread says it is partial and never claims to be equivalent. Checked with a SHACL validator against 31 cases.'),
    ("2 Dec 2026", f'{rel("v0.6.0-dev.53")}: two fixes and a decision. In a repository that is its own knowledge base, <code>brief</code> at the root now answers for the whole knowledge base instead of refusing; which project a brief is for is proved in Lean. <code>stale</code> now checks the evidence a run cites in an attached store, at the commit it names. And the vocabulary stays Writfold&rsquo;s own TOML: measured against SHACL on 31 cases, the two agree on complete input and differ where Writfold says <em>unknown</em>, so a standard export is planned rather than a standard source.'),
    ("2 Dec 2026", f'{rel("v0.6.0-dev.52")}: premise pins, where the run graph meets the knowledge base. A plan step can name the records it relies on (<code>premise=&lt;ID&gt;</code>); <code>plan advance</code> records their exact revisions, and a done step whose premise later changed or vanished reads <code>!stale</code>, naming the record, while staying done. A step with no premise reads as before. Proved in Lean.'),
    ("2 Dec 2026", f'{rel("v0.6.0-dev.51")}: two fixes. <code>kb vocab --json</code> lists a lifecycle&rsquo;s invariants, and two index rebuilds in one process no longer share a temporary file, which could end a write with a bare &ldquo;No such file&rdquo; error or publish an empty index.'),
    ("2 Dec 2026", f'{rel("v0.6.0-dev.50")}: guardrails over the vocabulary. A query can be a gate: <code>find --where &hellip; --expect none</code> passes only after a whole scan finds nothing, and <code>@record</code> points it at the record the gate is run for. A lifecycle can declare invariants (<code>never "retired -> active"</code>, every state reaches a final one, every path passes through a state), checked over its table and reported with the path that breaks them. <code>kb lint</code> checks that the gates a lifecycle names exist and see their record. A model of the gated write, checked with TLA+, found a narrow window where receipts were judged against a second read of the record; that is fixed. A guide walks one domain through the whole journey.'),
    ("2 Dec 2026", f'{rel("v0.6.0-dev.49")}: the knowledge base answers in the vocabulary&rsquo;s words. <code>find --where</code> lists the assets of a kind or below it, in a state, with a field value or a link, and says <code>none</code> only after reading every record; <code>delta --where</code> narrows what changed since a revision the same way. <code>kb path</code> prints a path of links between two records only when each hop checks out, <code>context</code> and <code>impact --rel</code> follow chosen relations, and <code>kb vocab next</code> lists the lifecycle steps a record may take now, with the gates each needs and the command to run.'),
    ("2 Dec 2026", f'{rel("v0.6.0-dev.48")}: citing the vocabulary. A note or record can cite a kind, relation, lifecycle, field, state or edge with <code>cite make --kind vocab</code>; <code>stale</code> says whether the declaration is unchanged, changed, renamed or gone, and says it cannot tell when the vocabulary was not read whole. <code>kb lint --records</code> reports a reference to a name that does not exist at the line where it is written, with a suggestion, and <code>uses</code> and <code>context</code> show what cites a declaration. Indexes rebuild once after this update.'),
    ("2 Dec 2026", f'{rel("v0.6.0-dev.47")}: the vocabulary as one model. <code>kb vocab --json</code> prints the whole vocabulary in a normal form: each kind with its ancestors and where each requirement came from, each relation, each lifecycle edge with what it needs. The checks Writfold runs over vocabulary files agree with the Lean model on 28 shared cases, held by the quality gate, and the grammar reference page is held to the reader by a golden corpus. A new guide page walks one domain from taxonomy to guardrails.'),
    ("2 Dec 2026", f'{rel("v0.6.0-dev.46")}: lifecycle steps that need a gate. A lifecycle can say a step needs a gate, such as <code>"deprecated -> retired" = ["gate:decommission"]</code>; <code>status --set</code> along it needs a current receipt of that gate about that record, in its present bytes, and names the command to run when there is none. <code>gate run NAME --record ID</code> takes such a receipt. A step taken by hand across a gated edge is flagged by <code>vocab check --since</code>. The whole vocabulary also gains one model in Lean: when a vocabulary is well formed, a checker proved sound and complete against it, and what it means for a record to fit.'),
    ("2 Dec 2026", f'{rel("v0.6.0-dev.45")}: counted relations. A relation can say how many each record of its kind takes: <code>each_from = "one"</code>, <code>"some"</code> or <code>"at-most-one"</code>. <code>vocab check</code> and <code>context</code> flag a service with no owner or with two; <code>record link</code> refuses the second owner. A count over relationship files that could not all be read is unknown, never a pass, and two different ends are a misfit either way, proved in Lean.'),
    ("2 Dec 2026", f'{rel("v0.6.0-dev.44")}: richer vocabularies. A kind can name a parent with <code>is_a</code> and inherits its required keys, fields and lifecycle; a field can declare a type, bounds and allowed values, and a record&rsquo;s value is checked without coercion; a subdirectory is a namespace, written <code>infra/service</code>. Mistakes in vocabulary files are reported at the line and column where they were made, with a suggested fix: names that refer to nothing, unreachable states, loops in <code>is_a</code>, bounds no value meets. The decisions are proved in Lean.'),
    ("2 Dec 2026", f'{rel("v0.6.0-dev.43")}: bundled candidates and an honest vocabulary history check. A delivery candidate can hold several named parts under one digest, such as a pull request&rsquo;s title and body; each part is checked, and the guard passes a post only when every part it carries is the candidate&rsquo;s. <code>vocab check --since</code> now gives one verdict over the records and the changes since a revision, so it never reads <code>conforms</code> beside a change that left its table. The plan for richer vocabularies (subkinds, typed fields, counted relations, gated lifecycle steps and namespaces, in TOML) is accepted.'),
    ("1 Dec 2026", f'{rel("v0.6.0-dev.42")}: a team&rsquo;s own vocabulary. Declare asset kinds, relations and lifecycles as TOML files under <code>.writfold/vocabulary/</code>. <code>find</code> and <code>context</code> flag a record that does not fit, citing the declaration; <code>record link</code>, the new <code>record asset</code> and catalog plans refuse one; <code>status --set</code> moves an asset or relationship only along its declared lifecycle, an exception only with <code>--note</code>, kept on the record. <code>kb vocab</code> lists what is declared, <code>kb vocab check</code> says whether the KB conforms, and <code>--since REV</code> finds hand edits off the table. A KB without the directory behaves as before. <code>kb init --example vocabulary</code> starts one.'),
    ("1 Dec 2026", f'{rel("v0.6.0-dev.41")}: runs reopened on the record. <code>status RUN --set open</code> on a closed run needs <code>--note</code>, keeps the close beside the reopen, and is refused while another open run carries the run&rsquo;s key; setting the state a run already has writes nothing. A run whose sidecar cannot be read reads <code>other</code>, flagged, never open. The decisions are proved kernels over a lifecycle table, and the run-key model checks closing and reopening. <code>guard check --json</code> names each rule&rsquo;s ways past, <code>guard status --ways</code> lists them all, and two recipes print the person-only ones as guard rules or Claude Code permissions. The entities page gains a glossary.'),
    ("1 Dec 2026", f'{rel("v0.6.0-dev.40")}: state changes proved. A new law says which changes a record&rsquo;s state can take and by which passage: off the table, refused; by the way past, never clean; after a final state, nothing. The decision table, how a plan step closed and which step is current are proved to follow it. All 958 required theorems are in the proof record, the kernel crate has no unchecked arithmetic outside one accepted function, and refusals now keep the underlying error. Resume cursors from an earlier release are refused; run the verb again.'),
    ("1 Dec 2026", f'{rel("v0.6.0-dev.39")}: guard rules, second round. <code>require = ["never"]</code> makes a rule that always takes its action, so a person can be asked before every <code>gate waive</code>, and with <code>agents</code> a call can be kept for one actor. <code>repos = ["@declared"]</code> applies a rule only to repositories declared in the knowledge base, never to a scratch clone of a gist. A spawn of a reviewer can wait until its invocation is prepared, so its report can be bound. <code>status --set closed --idle 14d</code> closes the idle runs that close clean and shows what the rest still owe. Two recipes: a gate whose command asks a model (Writfold reads its exit status and kept result, nothing more), and a check of the labels of a JSON or SVG payload.'),
    ("1 Dec 2026", f'{rel("v0.6.0-dev.38")}: run records opened once, closed on the record, published. <code>checkpoint --new-run --key K</code> continues the one open run that carries the key instead of opening another, and refuses to choose when two clones each opened one. A KB can say what a close needs in <code>.writfold/runs.toml</code>; <code>--incomplete --note</code> closes an unfinished run on the record with what it owed. Session start now says when this clone holds commits or files that are on no other machine, and a stop rule can require <code>kb.published</code>. Underneath: a law for changing a record&rsquo;s state and the run a key names, proved in Lean and model-checked, and a register that ties every record format Writfold writes to its definition in Lean.'),
    ("30 Nov 2026", f'{rel("v0.6.0-dev.37")}: an unresolved answer is not a no. A gate can list the exit statuses that mean its check did not run (a wrapper&rsquo;s 127 for a missing checker), which then read unknown instead of failed. A checklist row whose cited file is not in this clone says the file is not here, never that it moved, and <code>kb lint</code> names every such row. A receipt or statement that no longer reads can be set aside on the record, with a reason, so it stops holding a run&rsquo;s gates; editing the file undoes it. Proved in Lean. <code>kb lint</code> also warns about a gate command that would not start.'),
    ("30 Nov 2026", f'{rel("v0.6.0-dev.36")}: who may answer a checklist. A checklist can name the kinds of evidence it takes, so a note an agent wrote about its own work no longer covers a review item, and can ask every item for evidence made for it; an item can require the reviewer&rsquo;s own report, by agent profile. The rule behind it is a new law, proved in Lean. An owed item&rsquo;s next step is now a command that works, proposing only references that would answer it. Guard rules can require that a file was read while it still has the bytes read, that an agent of a type was spawned, or that a tool was called, and can apply to some agent types only. Statements record the session that wrote them.'),
    ("30 Nov 2026", f'{rel("v0.6.0-dev.35")}: no silent remainder on the read side. <code>impact --manifest</code> no longer says complete when a knowledge-base file could not be read, so a scope gate never keeps a list nobody read in full. <code>kb stale</code> counts citations in files that are not records, and <code>index status</code> names the files Git ignores. A reviewer can excuse a paragraph that makes no claim with one printed command, and editing the paragraph undoes it; who may take something out of a count is a new law, proved in Lean. A table says what every verb writes, and a test runs every read verb and hook on a clone and checks no tracked file changed. <code>handoff check</code> names the right reason for a checklist gate.'),
    ("29 Nov 2026", f'{rel("v0.6.0-dev.34")}: rules about what already happened. A guard rule can require <code>saw:shell:writfold kb find</code> or <code>saw:skill:NAME</code>: a search is refused until the harness has reported the lookup in this session, since the context was last cut and by the same agent, and the refusal names the command. Only when such a rule exists does the hook keep a local ledger of the calls, one line each, never committed and never tool output; a ledger with a torn line answers &ldquo;cannot tell&rdquo;, never &ldquo;no&rdquo;. <code>kb guard record</code> does the same for other harnesses. The decision is proved in Lean and the ledger is model-checked.'),
    ("29 Nov 2026", f'{rel("v0.6.0-dev.33")}: a check that never ran is never a pass. A gate definition whose <code>argv</code> holds <code>&amp;&amp;</code> or <code>||</code>, or starts with a shell word such as <code>!</code>, is now refused where it is defined: no shell reads <code>argv</code>, so <code>["true", "&amp;&amp;", "cargo", "test"]</code> used to run <code>true</code> and record a pass without running the tests. Run <code>writfold kb lint</code> before upgrading; the help line gives the <code>sh -c</code> form. The guides now say how records written by an earlier release read. The decision is proved in Lean.'),
    ("29 Nov 2026", f'{rel("v0.6.0-dev.32")}: lookups that know the project. <code>find --context project=P</code> lists P&rsquo;s records first among name matches, marks each moved row with why, and shows up to five links under an exact hit; without the flag every answer is as before. Session start names the project it is in and the flag to pass, injects the current run&rsquo;s handover packet with its complete or partial word, and says what it cut to fit its limit instead of dropping a part silently. Releases now refuse a binary whose lookups are slower than a stated budget. The ordering and the link count are proved in Lean.'),
    ("28 Nov 2026", f'{rel("v0.6.0-dev.31")}: outbound calls nobody listed, and claims inside text. Under an <code>unclassified</code> policy the delivery guard classifies every command and tool call, not only the posting commands it names: a call no list covers passes, is logged, asks or is denied, and a program that runs its arguments (<code>bash -c</code>, <code>eval</code>) counts as unclassified. A route can read the body from a positional file. A delivery mode can require a minimum number of citations, and <code>claims.accounted</code> requires every paragraph to be cited or tagged as inferred or open. Every universal word now has a row in a register with its theorem, and convention literals such as <code>origin</code> are refused outside named resolvers.'),
    ("28 Nov 2026", f'{rel("v0.6.0-dev.30")}: a guard any harness can ask. <code>kb guard check</code> gives the guard&rsquo;s decision for a call from any agent harness or wrapper, with the same reasons the Claude Code hook gives, and its exit code is the decision; a binding file says how another harness reports its calls. A declared posture says what a call the guard cannot decide gets (a broken rule file, a missing required rule, no knowledge base): it passes by default, or asks, or is denied. A Stop rule can hold the end of a turn a stated number of times. Every proved kernel is now linked to the calculus or declared out, the quality gate runs tauten, and partial clones list the blobs their verdicts still need.'),
    ("27 Nov 2026", f'{rel("v0.6.0-dev.28")}: repositories you declare, and partial clones. A knowledge base can name each cited repository&rsquo;s URL and branch in Git text, so every machine judges citations at the same line and a fork never stands in for it. Blobless clones are decided by blob identity without fetching; what needs bytes the clone lacks says so instead of guessing. <code>resume</code> counts every file of a run and never calls a handover complete while files went unread. The laws of the calculus have their own page, and the kernels are being linked to them in Lean.'),
    ("27 Nov 2026", f'{rel("v0.6.0-dev.26")}: fork clones and a calculus in Lean. A clone whose <code>origin</code> is your fork is now judged at the remote that names the cited repository, so live evidence no longer reads <code>gone</code>; a clone that cannot say which reads <code>unverifiable</code>, and <code>kb repos</code> shows the remote it judged. The rule is proved in Lean, as is the calculus it rests on. Also in this preview, built since v0.6.0-dev.20: documents checked with your own Vale styles, agent profiles whose reports count only for the task they answer, research scopes with generated review units, a Claude Code adapter and a receiver hook.'),
    ("25 Nov 2026", f'{rel("v0.6.0-dev.20")}: prose rules for delivery drafts. A mode can check a draft against your own phrase and pattern rules, kept as data beside the deny lists. Each rule is advice or blocking: advice is shown and recorded and never holds the draft back, a blocking match fails, and editing a rule makes earlier checks stale. Code, inline code and URLs are skipped. A script check&rsquo;s findings are now kept when it passes, so an external linter can give advice. The rules count matches; they do not judge tone or truth. The decision is proved in Lean.'),
    ("24 Nov 2026", f'{rel("v0.6.0-dev.19")}: work that survives a new session. <code>resume --packet</code> gives a fresh session the run, its plan step, what is still owed and its drafts first, cut to a token budget, and reads <code>unknown</code> when something required did not fit. A gate can keep its checker&rsquo;s own report with the receipt (<code>retain</code>); a missing or edited report never passes, on any clone. An optional recipe runs a Plyrune check as an ordinary gate, exercised on stand-in reports. Receipts from the tools removed on 21 November are no longer read. The new decisions are proved in Lean.'),
    ("23 Nov 2026", f'{rel("v0.6.0-dev.18")}: the run list says what it cannot list. A directory under <code>runs/</code> without a manifest now makes <code>kb runs</code> read partial and is named, a manifest outside <code>runs/&lt;id&gt;/</code> is named as not a run, and a run in a state other than open or closed is flagged; <code>--open</code> still lists it, leaving out only closed runs. Both rules are proved in Lean.'),
    ("22 Nov 2026", f'{rel("v0.6.0-dev.17")}: missing history is no longer read as change. A shallow or single-branch clone, or a commit this machine never fetched, now leaves a citation <code>unverifiable</code> (<code>history-not-local</code>) instead of calling it changed or gone; what the bytes on disk can decide still reads the same, and the rule is proved in Lean. Three recipes, each run in the test suite: planning which clones a handoff needs, reconciling run counts by ID, and rehearsing a cutover in which the receiver refuses the author&rsquo;s evidence and accepts its own.'),
    ("22 Nov 2026", f'{rel("v0.6.0-dev.16")}: faster releases, same answers. Proof claims now re-check only what a change can reach, the Lean translation is split per kernel module, so a mutant rebuilds only the theorems it can affect, and the unit tests run four binaries at a time. Every proof stage and gate still runs before each tag.'),
    ("21 Nov 2026", f'{rel("v0.6.0-dev.15")}: loops and asset catalogs. A plan step can repeat a template until its gates pass, <code>loop=attempt max=5</code>: each round is recorded by <code>plan again</code>, the cap is required, and a spent loop says stop and report. <code>kb catalog diff</code> turns a project&rsquo;s JSON inventory into a Git patch of asset records to review and apply; a broken or conflicting input prints no patch. A rename refreshes the index in 3&nbsp;s instead of 32 on a 50,000-file knowledge base, and <code>handoff check</code> refuses while any evidence cannot be read.'),
    ("21 Nov 2026", f'{rel("v0.6.0-dev.14")}: gates a receiver can trust, and large knowledge bases. A gate directory that cannot be listed is reported and never read as empty. <code>writfold kb handoff check</code> judges the gates an operator requires, read at a policy commit, on the candidate commit: only a current mechanical pass counts, never a waiver, a skipped step or a changed definition. <code>index verify</code> runs in constant memory (2.5&nbsp;GB to 19&nbsp;MB on a generated two-million-link knowledge base) and repairs only the index it compared; a one-file edit refreshes in under a second instead of 22; <code>impact</code>, <code>uses</code> and <code>context</code> stop at a work limit and say so.'),
    ("21 Nov 2026", f'{rel("v0.6.0-dev.13")}: the same warning on every clone. <code>brief</code>, <code>context</code>, <code>why</code> and the session-start count read committed check receipts the way the gates do, so a <code>gone</code> citation checked on one machine shows on another before any local check, with the receipt it came from. Each <code>kb</code> command has its own <code>--help</code>, a mistyped verb or flag gets a suggestion, and <code>--color</code> is new. Tuft, the assessed gate and <code>kb edit apply</code> are removed.'),
    ("21 Nov 2026", f'{rel("v0.6.0-dev.12")}: evidence across machines. A store can let its pinned verdicts be recorded, so a clone without the store reads the recorded verdict instead of &ldquo;unverifiable&rdquo; and a gate needing that evidence can be met there. A Markdown record can list <code>aliases</code> that <code>find</code> answers. Attestations and waivers carry a sequence number, so the later one stands even if the clock moved backwards. The recorded-verdict rule and which statement stands are proved in Lean.'),
    ("20 Nov 2026", f'{rel("v0.6.0-dev.11")}: finding records. <code>find</code> stems English words, so <code>migrating</code> finds &ldquo;migrations&rdquo; (the index is rebuilt once); <code>find --limit N</code> stops after a record&rsquo;s own ID; session start lists the records the branch, the run&rsquo;s task and the repository name. A checklist can require that an item&rsquo;s cover cite a look that kept a snapshot. Which hits become rows, what a decision&rsquo;s state change needs and the snapshot rule are proved in Lean.'),
    ("19 Nov 2026", f'{rel("v0.6.0-dev.10")}: stores that point back and snapshots. A store directory whose README names a record in <code>subject:</code> is listed by <code>kb context</code> and <code>kb uses</code> on that record, marked as the store&rsquo;s claim. <code>observe --snapshot</code> keeps the bytes an agent looked at in a pinned store, committed by you, and the look counts as evidence only while that snapshot holds. Both rules are proved in Lean.'),
    ("19 Nov 2026", f'{rel("v0.6.0-dev.9")}: evidence that answers its item. A checklist item can require evidence recorded for it, or a receipt of a named gate; <code>gate status</code> notes evidence shared across items. A gate&rsquo;s scope can include paths in another repository, so a docs change there makes it stale; a gate about outside state can age by a catalog kind; a look that found nothing ages and can pin what it searched. The decisions are proved in Lean.'),
    ("18 Nov 2026", f'{rel("v0.6.0-dev.8")}: run artifacts: <code>checkpoint --artifact</code> records what a run made in an attached store (a test suite, a fuzz reproducer, review notes) as pinned citations, and <code>resume</code> shows each with its standing.'),
    ("18 Nov 2026", f'{rel("v0.6.0-dev.7")}: attached stores: a Git repository of disposable evidence, declared once, found on every machine and cited at its pinned commit, so tidying it never makes evidence stale.'),
    ("18 Nov 2026", f'{rel("v0.6.0-dev.6")}: several agent sessions on one machine, each with its own current run; <code>resume --here</code> for hand-overs; <code>plan repin</code>; <code>find --each</code>; a guide for adopting Writfold in an existing workflow, and a page of behaviour changes by release.'),
    ("17 Nov 2026", f'{rel("v0.6.0-dev.5")}: <code>deliver match</code> shows the same draft on every run when several hold the same text.'),
    ("17 Nov 2026", f'{rel("v0.6.0-dev.4")}: delivery modes other agents can rely on: the guard reads the exact text being posted, a mode says which checks may be waived, citations never leave in outward text, and posts are recorded. More of the core proved in Lean, a fix for a wrong result across two clones, and faster lookups.'),
    ("17 Nov 2026", f'{rel("v0.6.0-dev.3")}: your policy, applied the same way every time. A gate can say which outcomes meet it, a required step can refuse a skip, each run pins the policy it started under and says when it moved, and a finished plan says how it finished. <code>kb init</code> starts a knowledge base. More of the core is proved in Lean.'),
    ("16 Nov 2026", f'{rel("v0.6.0-dev.2")}: errors point at the exact place: every file you write reports the file, line and column, shows the line, and suggests a fix; <code>kb lint</code> checks them all at once.'),
    ("16 Nov 2026", f'{rel("v0.6.0-dev.1")}: guard rules read the command as the shell does; a plan step can owe a checked draft (<code>deliver:&lt;mode&gt;</code>); lookups find the right record first more often; <code>writfold watch</code> speaks plain words; and a smaller binary, now just <code>kb</code> and <code>watch</code>.'),
    ("15 Nov 2026", f'{rel("v0.5.0-dev.9")}: <code>kb stale --record</code> writes what a checker found to a tracked file you commit, so a clone without that checker can read it, for citation kinds that set a <code>max_age</code>. <code>record investigation</code> opens an investigation record.'),
    ("15 Nov 2026", f'{rel("v0.5.0-dev.8")}: <code>writfold watch</code> shows the project&rsquo;s records too: decisions, tracker, an impact tree and stale citations. <code>find --kind</code> lists records by kind.'),
    ("15 Nov 2026", f'{rel("v0.5.0-dev.7")}: <code>writfold watch</code> opens on a calm frame; <code>d</code> shows every detail.'),
    ("15 Nov 2026", f'{rel("v0.5.0-dev.6")}: the plan map in <code>writfold watch</code>, with an inspector for the selected step.'),
    ("14 Nov 2026", f'{rel("v0.5.0-dev.5")}: run progress in <code>writfold watch</code>: plan steps with their gates, the inbox, guard rules and a timeline.'),
    ("13 Nov 2026", f'{rel("v0.5.0-dev.3")}: <code>kb observe</code>, <code>kb repos</code>, and guard rules scoped to paths.'),
    ("13 Nov 2026", f'{rel("v0.5.0-dev.2")}: external checkers for citation kinds Git cannot check, and citations followed through renames.'),
    ("13 Nov 2026", f'{rel("v0.5.0-dev.1")}: guard rules and checklist gates.'),
    ("13 Nov 2026", f'{rel("v0.4.0-dev.1")}: plans, skills that add steps, your own delivery modes, proposals and <code>kb check</code>.'),
    ("12 Nov 2026", f'{rel("v0.3.0-dev.1")}: gates, <code>writfold watch</code> and delivery drafts.'),
    ("12 Nov 2026", f'{rel("v0.2.0-dev.1")}: the <code>kb</code> read and write commands, citations checked for staleness, and the Claude Code plugin.'),
])
def faq(q, a): return f"<details><summary>{q}</summary><p>{a}</p></details>"
FAQ = "".join([
    faq("Can I use Writfold today?", 'Yes, as a preview: <a href="/#try">install it</a> on Linux x86_64 or WSL2. It is built for one person and their agents, working on local clones.'),
    faq("Does it need a server or a database?", "No. One static binary and files in Git. Writfold keeps a local index for speed and can always rebuild it from Git."),
    faq("Does Writfold run or schedule my agent?", "No. It records the plan and what met each gate. The agent reads the current step, does the work its own way and asks to advance. Writfold runs no model and posts nothing."),
    faq("Can an agent skip a gate or a step?", "Yes, and it shows. A gate never run shows as open; a skipped step shows as skipped, with a reason and a name. Your policy can narrow this: a gate can refuse a waiver, and a required step can refuse a skip. A guard rule you add can deny a command such as <code>git commit</code> until the gates are met. It is a guard, not a lock: it only sees the commands Claude Code shows it."),
    faq("Is it formally verified?", f'In part. The decisions about plans, gates, checklists, delivery drafts, guard rules, your policy, which run is current for a session, how a store&rsquo;s citations are judged and whether a checklist item&rsquo;s evidence answers it and still holds, such as whether a step may be recorded as done and whether a receipt is still about the present bytes, are proved in Lean for every input, against the Rust that ships. The code that reads files into those decisions is tested, not proved. {guide("assurance", "The assurance guide")} has the details and the limits.'),
    faq("Other harnesses?", "The CLI works wherever an agent has a shell, and a receiver hook checks a push whatever produced it. The session-start brief and the guard rules come with the Claude Code plugin; a guard check any harness can call is planned."),
    faq("Is the source available?", 'Yes: <a href="https://github.com/writfold-dev/writfold">Writfold</a> is public, and this website is under the MIT license.'),
])
status = f'''  <main id="main" class="wrap" tabindex="-1">
    <section class="hero" aria-labelledby="status-title">
      <p class="eyebrow">Status</p>
      <h1 id="status-title">What runs today.<br><span>What comes next.</span></h1>
      <p class="lede">Writfold is a pre-release. This page lists what the preview runs, what is planned and what is not.</p>
      <p class="maturity"><span class="badge badge-today">Preview</span> <span><a href="{REL}">{VERSION}</a> · Updated {RELEASED}</span></p>
      <nav class="actions" aria-label="Page sections"><a href="#today">Runs today</a><a href="#next">Roadmap</a><a href="#changelog">Changelog</a><a href="#faq">FAQ</a></nav>
    </section>
    <section id="today" class="section" aria-labelledby="today-title">
      <div class="section-heading"><p class="eyebrow">01 / Runs today</p><h2 id="today-title">In the preview</h2><p>Each entry links to its guide. <a href="/#try">Install it</a>, or read the <a href="{README}">README</a>.</p></div>
      <div class="doc-links">{TODAY}</div>
      <p class="fine-print">Limits: one person and their agents, on local clones. Plans, policy, guard rules and external checkers are new: built and tested, with little real use behind them yet.</p>
    </section>
{IN_PROGRESS}    <section id="next" class="section" aria-labelledby="next-title">
      <div class="section-heading"><p class="eyebrow">02 / Roadmap</p><h2 id="next-title">Done, planned, and not planned</h2></div>
      <ol class="workflow">{ROAD}</ol>
    </section>
    <section id="changelog" class="section" aria-labelledby="changelog-title">
      <div class="section-heading"><p class="eyebrow">03 / Changelog</p><h2 id="changelog-title">What changed</h2><p>One line per release; the <a href="{RELEASES}">release notes</a> carry the detail.</p></div>
      <ol class="changelog">{LOG}</ol>
    </section>
    <section id="faq" class="section" aria-labelledby="faq-title">
      <div class="section-heading"><p class="eyebrow">04 / FAQ</p><h2 id="faq-title">Common questions</h2></div>
      <div class="faq">{FAQ}</div>
    </section>
  </main>
'''
page("status.html", "Status — Writfold",
     f"What runs in the Writfold preview {VERSION}, what is next, a short changelog and FAQ.", "/status.html", status)

build_how()

# ---------------------------------------------------------------- 404 and redirects
page("404.html", "Page not found — Writfold", "This page is not part of writfold.dev.", None,
     '''  <main id="main" class="wrap error-page" tabindex="-1"><p class="eyebrow">404 / Page not found</p><h1>This page isn't in the record.</h1><p>The address may have changed, or the page may never have existed.</p><div class="actions"><a class="button" href="/">Back to the overview</a><a href="/how.html">How it works</a><a href="/status.html">Status</a></div></main>
''')
STUBS = {"earlier.html": ("/", "the overview"), **{name: ("/how.html", "How it works") for name in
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
