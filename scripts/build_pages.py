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
        <p class="fine-print">Prints its plan first; asks before touching <code>~/.claude</code>. <a href="/quickstart.html#install">What it does <span aria-hidden="true">→</span></a></p>
      </div>
      <p class="maturity"><span class="badge badge-today">Preview</span> <span><a href="{REL}">{VERSION}</a>, {RELEASED}. Linux x86_64 or WSL2. <a href="/quickstart.html">Quickstart</a> · <a href="/assurance.html#preview">Status</a></span></p>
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
      <p><code>writfold watch</code> shows the plan in your terminal: <a href="/concepts.html#execution">a capture</a>.</p>
      <p>A finished plan says how it finished: <code>complete</code>, <code>complete-with-exceptions</code>, <code>policy-moved</code>.</p>
      <p class="fine-print">Gates report; they block nothing by themselves. A guard rule you add can deny a command such as <code>git commit</code> until they are met, and <a href="/concepts.html#execution">your policy</a> says which outcomes meet a gate.</p>
      {more('<a href="/quickstart.html">the five-minute quickstart, with real output</a>')}
    </section>

    <section id="ladder" class="section" aria-labelledby="ladder-title">
      <div class="section-heading"><p class="eyebrow">The ontology ladder</p><h2 id="ladder-title">Taxonomy, ontology, knowledge base, guardrails</h2><p>Your team&rsquo;s words, in four rungs, each built on the one below: the kinds of thing there are, how they relate and change, the records that are instances of both, and the rules that hold all three. Declaring is optional at every rung; a knowledge base with no vocabulary behaves as it always did.</p></div>
      <figure class="diagram-figure">{diagrams.ladder()}<figcaption><span class="chip chip-parts">Drawing</span> Each rung declares its words in TOML under <code>.writfold/vocabulary/</code>, flags the records that do not fit when it reads, and refuses the writes that would not fit.</figcaption></figure>
      <dl class="callouts">
        <div><dt><code>is_a</code> Declared</dt><dd>Kinds in a tree with required and typed fields, relations with their ends and counts, lifecycles whose states change only along declared edges. A mistake is reported at the line where it was made.</dd></div>
        <div><dt><code>find --where</code> Asked</dt><dd>Records by kind, state, field and link, paths between them, and what a record may do next. Every row cites the declaration and the link behind it, and &ldquo;none&rdquo; is said only after every record was read.</dd></div>
        <div><dt><code>[needs]</code> Held</dt><dd>A query is a gate (<code>--expect none</code>), and a lifecycle edge can need that gate passed for the very record that crosses it. A receipt goes stale when anything it read moves.</dd></div>
      </dl>
      {more('<a href="/concepts.html#knowledge">the four rungs</a>', guide("ontology-ladder", "the ladder guide"))}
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
  </main>
'''
page("index.html", "Writfold — Git-native project continuity for coding agents", DESC_HOME, "/", index)

# ---------------------------------------------------------------- captures and files
# The demo repository `harbor` is kept at its real paths in scripts/examples/story/harbor/,
# and scripts/examples/story-demo.sh runs every command the pages show with the release
# binary. What it printed is kept in scripts/examples/story/output/<beat>.site.txt (shortened
# by story-trim.py); panels are cut from those files with shot(), so no output is typed by
# hand (README, "Writing pages").
STORY = Path(__file__).parent / "examples" / "story"
REPO = STORY / "harbor"
SHOTS = STORY / "output"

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

# ---------------------------------------------------------------- quickstart
# One repository, harbor, and one run, "Batch ledger writes", in five beats. Every panel
# is cut with shot() from scripts/examples/story/output/<beat>.site.txt, which
# scripts/examples/story-demo.sh writes with the release binary (README, "Writing pages").
CAPTURED = (Path(__file__).parent / "examples" / "story" / "output" / "version.txt").read_text(encoding="utf-8").split()[-1]

def beat(sid, n, title, body):
    return f'''
    <section id="{sid}" class="section" aria-labelledby="{sid}-title">
      <div class="section-heading"><p class="eyebrow">{n} of 5</p><h2 id="{sid}-title">{title}</h2></div>
{body}
    </section>
'''

def panel(caption, *texts):
    return f'      <p>{caption}</p>\n      {pre("Command and its output", chr(10).join(texts))}'

QS = lambda page, cmd, **kw: shot(page, cmd, **kw)
quickstart = f'''  <main id="main" class="wrap" tabindex="-1">
    <section class="hero" aria-labelledby="qs-title">
      <p class="eyebrow">Quickstart</p>
      <h1 id="qs-title">One repository.<br><span>One run, five steps.</span></h1>
      <p class="lede">A small Rust service, <code>harbor</code>, and one task: <em>Batch ledger writes</em>. You install Writfold, recover what the project already knows, plan and check the change, hand it to another machine, and close it with a reflection. Every panel is real output of <code>writfold {CAPTURED}</code>, trimmed: <code>…</code> stands for a run ID, a digest, a path or lines left out.</p>
    </section>
{beat("install", 1, "Install and start", f"""      <p>One static binary for Linux x86_64 or WSL2. The installer prints its plan first, with every path it will touch, and asks before it adds the Claude Code plugin.</p>
      {copy_line(ONE_LINER, "Install command")}
      {panel("To see the plan without installing, add <code>-s -- --dry-run</code>. Here the same script runs from a saved copy:",
             QS("install", "--dry-run", keep=[r"^  (version|platform|verify|install|plugin|untouched) ", r"^Dry run"]))}
      <details class="manual"><summary>What the installer does, and doing it by hand</summary>
        <ul class="steps">
          <li>downloads <code>writfold-x86_64-linux-musl</code> and its <code>.sha256</code> from the GitHub release into a temporary directory;</li>
          <li>checks the SHA-256 against the release and against the checksum pinned in the script, before installing anything;</li>
          <li>writes one file, <code>~/.local/bin/writfold</code>, without sudo and without editing your shell startup files;</li>
          <li>asks before running the <code>claude</code> CLI to add the plugin; with no terminal to ask on, it prints the two commands instead.</li>
        </ul>
        <p class="fine-print">Options: <code>--no-plugin</code>, <code>--plugin</code>, <code>--yes</code>, <code>--prefix DIR</code>, <code>--version V</code>. <a href="/install.sh">Read the script</a>, or install by hand:</p>
        {pre("Manual download and install commands", MANUAL, "shell")}
        <p class="fine-print">The full version is the {guide("install", "install guide")}.</p>
      </details>
      {panel("In the repository, <code>kb init</code> makes it a knowledge base. It writes one file and commits nothing.", QS("install", "kb init", keep=[r"^wrote", r"next:"]))}""")}
{beat("recover", 2, "Recover what the project knows", f"""      <p>A new session reads a brief, not the whole project. harbor already holds a decision, accepted in review, that cites two lines of <code>src/ledger.rs</code>; a later commit moved those lines. (Citations into harbor are found through <code>WRITFOLD_KB_REPOS=~/src</code>.)</p>
      {panel("The brief lists the decision and the recent commits, and says a citation has not been checked yet:", QS("recover", "kb brief", keep=[r"^kb ", r"^decision", r"^  why", r"no cached verdict"]))}
      {panel("<code>kb stale</code> checks every citation against Git. The cited lines are still there, two lines lower:", QS("recover", "kb stale"))}
      {panel("Now ask why. Every line of the answer names the file and line it came from, and the moved evidence is flagged:", QS("recover", "kb why"))}""")}
{beat("plan", 3, "Plan and check", f"""      <p>A run is one task. Its plan is a list of steps and the gates each one owes; a gate is a check you define, here the unit tests. Writfold records the steps and the agent does the work.</p>
      {file_panel(".writfold/plans/change.toml")}
      {panel("Start the run with a note, and give it the plan. The repository&rsquo;s policy adds a <code>reflect</code> step at the end of every plan.",
             QS("plan", "--new-run", keep=[r"^run ", r"^checkpoint", r"note:"]), QS("plan", "plan set", keep=[r"^step", r"^plan", r"next:"]))}
      {panel("The agent changes one constant in <code>src/ledger.rs</code> and runs the check. The receipt is tied to the exact bytes it checked; edit them and the gate is owed again.",
             QS("plan", "gate run unit", head=1), QS("plan", "gate status", keep=[r"^gate"]))}
      {panel("A step is recorded done only when every gate it owes is met:", QS("plan", "plan advance", keep=[r"^step", r"^plan", r"next:"]))}""")}
{beat("handover", 4, "Hand it over", f"""      <p>The run&rsquo;s files are plain text in the repository. Write a note for whoever picks it up, then commit and push them with everything else.</p>
      {panel("On the first machine:", QS("handover", "kb checkpoint", keep=[r"^checkpoint", r"note:"]), QS("handover", "git push"))}
      {panel("On another machine, a fresh clone resumes the run: where the plan stands, what is still owed and the last note. <code>--here</code> makes it this session&rsquo;s current run.",
             QS("handover", "git clone"), QS("handover", "--here", keep=[r"^plan", r"^  next", r"^gate", r"^checkpoint", r"note:"]))}""")}
{beat("reflect", 5, "Reflect", f"""      <p>The last step owes a reflection: a note that starts <code>reflection:</code>, and either a proposal or a line that starts <code>no proposal</code>. The gate shows that they were written, not that they are good; a person reads them.</p>
      {panel("The agent records what it learned and proposes one ticket. A proposal is a record not yet written: it waits until you accept or drop it.",
             QS("reflect", "reflection:", keep=[r"^checkpoint", r"note:"]), QS("reflect", "propose ticket", keep=[r"^proposal", r"accept:"]))}
      {panel("The check passes, the last step closes, and the plan says how it finished:",
             QS("reflect", "gate run reflected", head=1), QS("reflect", "plan advance", keep=[r"^plan"]))}
      <p>Nothing is learned automatically and no model is trained. Using past reflections in later runs is <a href="{ISSUES}108">planned</a>.</p>""")}
    <section id="next" class="section" aria-labelledby="next-title">
      <div class="section-heading"><h2 id="next-title">Run it yourself</h2></div>
      <p><a href="https://github.com/writfold-dev/writfold-dev.github.io/blob/main/scripts/examples/story-demo.sh"><code>story-demo.sh</code></a> builds harbor in a scratch directory and runs every command above, in order, with the binary on your <code>PATH</code>. The {guide("tour", "tour")} and the {guide("README", "guides")} go further.</p>
    </section>
  </main>
'''
page("quickstart.html", "Quickstart — Writfold",
     "Writfold in five steps on one demo repository, with real output: install, recover what the project knows, plan and check, hand over to another machine, reflect.",
     "/quickstart.html", quickstart)

# ---------------------------------------------------------------- concepts
# One model in five parts, in the order of the quickstart's journey. Each part is a few
# paragraphs, at most one real file or capture, and the guides that hold the detail.
def part(sid, eyebrow, title, body, figure, links):
    return f'''
    <section id="{sid}" class="section" aria-labelledby="{sid}-title">
      <div class="section-heading"><p class="eyebrow">{eyebrow}</p><h2 id="{sid}-title">{title}</h2></div>
{body}
      {figure}
      {more(*links, lead="The guides")}
    </section>
'''

concepts = f'''  <main id="main" class="wrap" tabindex="-1">
    <section class="hero" aria-labelledby="concepts-title">
      <p class="eyebrow">Concepts</p>
      <h1 id="concepts-title">Knowledge, a plan,<br><span>and evidence that holds.</span></h1>
      <p class="lede">Writfold keeps what a project knows, what an agent is doing and what has been checked as plain files in Git. Every answer it gives is computed from those files, the same on every machine. This page is the model behind the <a href="/quickstart.html">quickstart</a>, in five parts.</p>
    </section>
{part("knowledge", "1 / Knowledge", "Your project&rsquo;s words, in four rungs", """      <p>Records are Markdown and JSON files: decisions, tickets, investigations, assets and the links between them. A local SQLite index is derived from them and can always be rebuilt. <code>kb brief</code>, <code>why</code>, <code>find</code> and <code>impact</code> answer from it, and every row names the file and line it came from.</p>
      <p>You can declare your own vocabulary, in four rungs, each built on the one below. A <strong>taxonomy</strong> of kinds with typed fields; an <strong>ontology</strong> of relations and lifecycles whose states change only along declared edges; the <strong>knowledge base</strong> of records that are instances of both; and <strong>guardrails</strong>, rules that hold all three. A record that does not fit is flagged when it is read, and a write that would not fit is refused. <code>find --where</code> asks in your words and says &ldquo;none&rdquo; only after every record was read. Declaring is optional at every rung.</p>""",
     f'<figure class="diagram-figure">{diagrams.ladder()}<figcaption><span class="chip chip-parts">Drawing</span> Each rung declares its words in TOML under <code>.writfold/vocabulary/</code>.</figcaption></figure>',
     [guide("ontology-ladder", "the ontology ladder"), guide("vocabulary", "vocabulary"), guide("kb-layout", "the knowledge base layout")])}
{part("execution", "2 / Execution", "A plan of steps that owe gates", """      <p>A <strong>run</strong> is one task. Its <strong>plan</strong> is a list of steps, spliced from templates, and each step names the <strong>gates</strong> it owes: checks you define, such as your tests, a statement someone must make, or a rule over the run&rsquo;s own records. A step is recorded done only when every gate it owes is met. The run&rsquo;s files are only ever added, and every read folds them into the same plan, whatever order Git lists them in.</p>
      <p>Your <strong>policy</strong> says what counts: which outcomes meet a gate, and which steps every plan must hold and none may skip. A Claude Code <strong>skill</strong> can add its own steps when it loads. A <strong>guard rule</strong> denies a command such as <code>git commit</code> until the run&rsquo;s gates are met; it sees only the calls the harness shows it, so it is a guard, not a lock. A <strong>delivery mode</strong> checks a draft, such as a commit message or a pull request comment, before you post it. Writfold sends nothing and runs no model: the agent does the work.</p>""",
     f'<figure class="example"><figcaption><span class="chip chip-today">Captured</span> <code>writfold watch</code> on a test fixture: the runs, the selected run&rsquo;s plan, and the next step with what it owes. Drawn in a subset of DejaVu Sans Mono (<a href="/assets/term-LICENSE.txt">licence</a>).</figcaption>{frame("home")}</figure>',
     [guide("run-graph", "plans"), guide("gates", "gates"), guide("policy", "policy"), guide("skills", "skills"), guide("hooks", "guard rules"), guide("delivery-modes", "delivery modes"), guide("watch", "watch")])}
{part("evidence", "3 / Evidence", "Receipts tied to bytes, citations that say when they moved", """      <p>Running a gate leaves a <strong>receipt</strong> tied to the exact bytes in the gate&rsquo;s scope. Whether it still holds is decided on every read: edit a file it checked and the receipt is <code>stale</code>, so the gate is owed again. A statement is shown as attested and a waiver as waived, never as passed, and a check that could not run is <code>unknown</code>, never a pass. A gate can also name the records it rests on, its <strong>premises</strong>; when one of them moves, the receipt is stale.</p>
      <p>A <strong>citation</strong> pins a source to a commit, a path, a line range and a digest of the lines. <code>kb stale</code> reports each as fresh, moved, changed or gone, and an answer that rests on one says so. A clone that cannot check a source reads it as unverifiable, never as fresh.</p>""",
     file_panel(".writfold/gates/unit.toml"),
     [guide("gates", "gates"), guide("validation", "validation"), guide("assets", "what a citation points at")])}
{part("continuity", "4 / Continuity", "Runs that survive the session", """      <p>Each agent session works in its own <strong>run</strong>, and each work tree has its own current run, so two agents on one machine never judge each other&rsquo;s commits. A <strong>checkpoint</strong> is a note in the run for whoever picks it up. Commit and push the run&rsquo;s files with the code, and a fresh clone on any machine resumes it with <code>kb resume</code>: where the plan stands, what is owed and the last note. <code>kb brief</code> gives the project&rsquo;s state at the start of a session; the Claude Code plugin adds it for you.</p>
      <p>Evidence worth citing but not worth curating, such as timings and reproducers, can live in an <strong>attached store</strong>: a Git repository of its own, declared once. A citation into it is judged at the commit it names, so tidying the store never makes evidence stale.</p>""",
     file_panel("runs/run-…/checkpoint.md", lang="md", source=SHOTS / "checkpoint.md"),
     [guide("hooks", "sessions and hooks"), guide("stores", "attached stores"), guide("feeding-back", "writing records")])}
{part("improvement", "5 / Improvement", "Reflection a person reviews", f"""      <p>A run can end with a <strong>reflection</strong>: a checkpoint note that starts <code>reflection:</code>, and up to three cited <strong>proposals</strong> or a line that starts <code>no proposal</code>. A proposal is a record not yet written; it waits until you accept or drop it. A gate over the run&rsquo;s own records shows that the reflection was written, not that it is good, so pair it with a statement from whoever reviewed it.</p>
      <p>No model is trained and nothing is learned on its own. Using past lessons in later runs is <a href="{ISSUES}108">planned</a>.</p>""",
     "",
     [guide("feeding-back", "writing records and reflection"), guide("skills", "the writfold:evaluate skill")])}
  </main>
'''
page("concepts.html", "Concepts — Writfold",
     "The model behind Writfold in five parts: knowledge in your own words, a plan of steps that owe gates, evidence tied to bytes, runs that survive the session, and reflection a person reviews.",
     "/concepts.html", concepts)

# ---------------------------------------------------------------- assurance
# What stands behind each answer, by strength. Every claim links to the law, the guide
# section or the recorded result behind it, in the product repository on main.
MAIN = "https://github.com/writfold-dev/writfold/blob/main/"
LAWS = MAIN + "docs/writfold/laws.md"
def law(anchor, label):
    return f'<a href="{LAWS}#{anchor}">{label}</a>'
def src(path, label):
    return f'<a href="{MAIN}{path}">{label}</a>'
def sect(anchor, label):
    return f'<a href="{GUIDE}assurance.md#{anchor}">{label}</a>'

def block(sid, title, body):
    return f'''
    <section id="{sid}" class="section" aria-labelledby="{sid}-title">
      <div class="section-heading"><h2 id="{sid}-title">{title}</h2></div>
{body}
    </section>
'''

assurance = f'''  <main id="main" class="wrap" tabindex="-1">
    <section class="hero" aria-labelledby="assurance-title">
      <p class="eyebrow">Assurance</p>
      <h1 id="assurance-title">What is proved,<br><span>and what is only trusted.</span></h1>
      <p class="lede">Writfold says how strong each of its claims is, and where the claim is written down. What follows holds for the preview {VERSION}; each sentence links to the theorem, the model, the test or the recorded run behind it. An example on this site proves nothing by itself.</p>
    </section>
{block("boundary", "The boundary", f"""      <p><strong>Proved.</strong> The decisions are small pure functions in Rust, translated into Lean with Charon and Aeneas and proved there for every input: which plan step is current, whether a step may be recorded done, whether a receipt is still about the present bytes, whether a gate is met under your policy, whether a draft is ready and whether a guarded call passes ({sect("proved", "the proved kernels")}). The laws those decisions obey are theorems in plain Lean, each linked to the kernel that implements it ({src("docs/writfold/laws.md", "the laws page")}).</p>
      <p><strong>Model-checked.</strong> The write protocol and the index refresh ({src("spec/KbWrite.tla", "KbWrite")}) and the plan protocol across merging clones ({src("spec/RunGraph.tla", "RunGraph")}) are checked in TLA+ with a crash at any moment, and each dropped step of the protocol is a mutant that fails ({sect("model-checked", "the models")}).</p>
      <p><strong>Tested.</strong> Everything that turns files into the decisions&rsquo; inputs: the parsers, Git and file reads, the index and the output. Writes are kill-tested at every step of the protocol ({sect("tested", "the tests")}).</p>
      <p><strong>Trusted, not checked.</strong> That the agent cooperates, that <code>--by</code> names who acted, that hooks fire, and that the translation and Lean&rsquo;s kernel are sound. Model output and the quality of a statement or a reflection are not judged at all ({sect("trusted-not-checked", "what is trusted")}).</p>""")}
{block("unknown", "Partial and unknown answers", f"""      <p>An answer says what it looked at. &ldquo;None&rdquo; is said only when the whole universe was read: <code>find --where</code> answers <code>unknown</code>, never <code>none</code>, while a record could not be decided ({law("calculusnone_needs_whole", "none_needs_whole")}). A read that failed is <code>unknown</code>, never empty, and an unknown outcome never meets a gate ({law("calculusunknown_never_passes", "unknown_never_passes")}). A citation whose source cannot be reached here is <code>unverifiable</code>, never fresh or gone ({law("calculuschange_needs_refutable", "change_needs_refutable")}).</p>
      <p>Every word that claims all, none or a change (<code>complete</code>, <code>fresh</code>, <code>met</code>, <code>ready</code>) is listed with what it was about, what was read and where the rest is printed, in {sect("claims-register", "the claims register")}.</p>""")}
{block("receiver", "What a guard can hold", f"""      <p>A guard rule and a hook see only the calls the host shows them. A call made with no hook, by another harness or inside a script passes unseen, so every guard says it is a guard, not enforcement ({sect("limits", "the limits")}).</p>
      <p>The point that holds is the receiver. A pre-receive hook runs your policy&rsquo;s gates on a push and lands it only when <code>handoff check</code> accepts: a current mechanical pass for every required gate, never a statement, and never while the run&rsquo;s evidence could not all be read ({guide("receiver", "receiving work")}; the <code>handoff</code> kernel is among {sect("proved", "the proved ones")}).</p>""")}
{block("replay", "Results you can rerun", f"""      <p>The ontology journey takes one estate from declared words to a reviewed change, and {src("docs/guide/recipes/ontology-journey.sh", "its recipe")} runs it on any <code>writfold</code> binary ({guide("ontology-journey", "the journey")}).</p>
      <p>The instance replay generates small knowledge bases from seeds and compares every record&rsquo;s fit from the binary with the Lean definition run as code. On the v0.6.0-dev.60 release it compared 1,000 knowledge bases and found none differing ({src("fixtures/instance-replay/results/v0.6.0-dev.60.md", "the recorded run")}). That is bounded testing: agreement on generated cases says nothing about cases not generated ({sect("what-the-replay-checks", "what the replay checks")}).</p>""")}
{block("preview", f"Preview {VERSION}", f"""      <p>Released {RELEASED}, for Linux x86_64 or WSL2, for one person and their agents. A pre-release: formats and commands may still change.</p>
      <ul class="steps">
        <li><a href="{GUIDE}changes.md">Release notes</a>: what changed in each release</li>
        <li><a href="{RELEASES}">Releases</a>: every binary and its checksum</li>
        <li><a href="{GUIDE}README.md">What is built</a>: the status of each guide</li>
        <li><a href="{MILESTONES}">What is planned</a>: the milestones</li>
        <li><a href="{ISSUES}">Issues</a>: questions and reports</li>
      </ul>""")}
  </main>
'''
page("assurance.html", "Assurance — Writfold",
     "What stands behind Writfold's answers: what is proved in Lean, model-checked in TLA+, tested and only trusted; partial and unknown answers; what a guard can hold; results you can rerun.",
     "/assurance.html", assurance)

# ---------------------------------------------------------------- 404 and redirects
page("404.html", "Page not found — Writfold", "This page is not part of writfold.dev.", None,
     '''  <main id="main" class="wrap error-page" tabindex="-1"><p class="eyebrow">404 / Page not found</p><h1>This page isn't in the record.</h1><p>The address may have changed, or the page may never have existed.</p><div class="actions"><a class="button" href="/">Back to the overview</a><a href="/quickstart.html">Quickstart</a><a href="/concepts.html">Concepts</a></div></main>
''')
# Every address published before keeps a stub: a meta refresh and one link, no script.
EXECUTION = ("gates", "plans", "policy", "skills", "guards", "delivery")
STUBS = {"earlier.html": ("/", "the overview"), "status.html": ("/assurance.html#preview", "the release status"),
         "how.html": ("/quickstart.html", "the quickstart"),
         "docs.html": ("/quickstart.html", "the quickstart"), "glossary.html": ("/concepts.html", "Concepts"),
         **{name: ("/concepts.html", "Concepts") for name in ("tuft.html", "splicery.html", "weft.html")},
         **{f"how/{n}.html": ("/concepts.html#execution", "Concepts: execution") for n in EXECUTION},
         "how/ladder.html": ("/concepts.html#knowledge", "Concepts: knowledge"),
         **{f"how/{n}.html": ("/concepts.html#continuity", "Concepts: continuity") for n in ("sessions", "stores", "checkpoints")}}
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
