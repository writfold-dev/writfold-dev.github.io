"""Terminal mocks of the harness, each marked built, partial or planned.

The home page holds the slider of the final screens (`screens.py`, data in `harness-scenes.txt`);
harness.html lists them. decisions.html keeps scenes: `## id | title | state | status`,
a caption, then frames (`@@ bar title | label`, an optional `> ` sentence, and rows).
The rows are painted by `scripts/term.py`, which documents their tone letters.
"""
from html import escape
import re

from build_pages import ISSUES, SITE, page
from pages.screens import KIND, chip, issues, scenes
from term import rows


def parse(text):
    scenes = []
    for block in text.split('\n## ')[0:]:
        head, _, body = block.removeprefix('## ').partition('\n')
        sid, title, state, status = (part.strip() for part in head.split('|', 3))
        caption, *frames = body.split('\n@@ ')
        scene = {'id': sid, 'title': title, 'state': state, 'status': status, 'caption': caption.strip(), 'frames': []}
        for frame in frames:
            top, _, rest = frame.partition('\n')
            bar, label = (part.strip() for part in top.split('|', 1))
            lines = rest.rstrip('\n').split('\n')
            says = lines.pop(0)[2:] if lines and lines[0].startswith('> ') else ''
            scene['frames'].append({'bar': bar, 'label': label, 'says': says, 'lines': lines})
        scenes.append(scene)
    return scenes


def window(frame):
    says = f'<b>{escape(frame["says"])}</b> ' if frame['says'] else ''
    return f'''      <figure>
        <figcaption>{says}<small>{issues(frame["label"])}</small></figcaption>
        <div class="window"><div class="bar"><span class="lights" aria-hidden="true"><i></i><i></i><i></i></span><span>{escape(frame["bar"])}</span></div>
<pre class="t" tabindex="0">{rows(frame["lines"])}</pre></div>
      </figure>'''


def section(number, scene):
    frames = '\n'.join(window(frame) for frame in scene['frames'])
    return f'''    <section class="mock" id="{scene["id"]}" aria-labelledby="{scene["id"]}-title">
      <p class="eyebrow">{number:02} / <span class="state {scene["state"]}">{scene["state"]}</span></p>
      <h2 id="{scene["id"]}-title">{escape(scene["title"])}</h2>
      <p class="lede">{escape(scene["caption"])}</p>
      <p class="fine-print">{issues(scene["status"])}</p>
{frames}
    </section>'''


RFC = 'https://github.com/writfold-dev/writfold/blob/main/docs/rfcs/2026-12-18-harness-final-design.md'
SHOTS = f'{sum(s["kind"] == "shot" for s in scenes)} of {len(scenes)} are screenshots today.'
harness = f"""  <main id="main" class="wrap" tabindex="-1">
    <section class="hero" aria-labelledby="harness-title">
      <p class="eyebrow">Harness screens · The final design</p>
      <h1 id="harness-title">One session.<br><span>Every screen.</span></h1>
      <p class="lede">The Writfold harness in the terminal, from launch to resume: {len(scenes)} screens of one session, in order. This is the <a href="{RFC}">decided design</a>. The slider is on <a href="/#terminal">the home page</a>. The frames are design mocks until a screen is built and captured. No model, project or command ran, and harbor is an invented project.</p>
    </section>
    <p class="fine-print key">Each screen carries two marks. {chip('mock')} means the frame is drawn from the decided design; {chip('shot')} means it is a capture of the real app. {SHOTS} <span class="state partial">partial</span> names what is built on the product’s main branch and the issue for the rest. No screen is wholly <span class="state built">built</span> yet: each waits for at least one detail of this design. <span class="state planned">planned</span> names the issue that will build it. <a href="/#terminal">Use the slider on the home page</a>; the list below links to each screen.</p>
    <ol class="screens">
{chr(10).join(f'      <li><a href="/#{s["id"]}">{escape(s["title"])}</a> {chip(s["kind"])} <span class="state {s["state"]}">{s["state"]}</span> <small>{issues(s["status"])}</small></li>' for s in scenes)}
    </ol>
    <section class="mock" id="decided" aria-labelledby="decided-title">
      <p class="eyebrow">What was decided</p>
      <h2 id="decided-title">True first. Then familiar.</h2>
      <p class="lede">The screen says only what the harness knows, and the same events paint the same frame. So there is no spinner and no clock, a key hint appears only while its key does something, and a receipt never claims more coverage than its result had. Inside those limits it looks and moves like Claude Code.</p>
      <p class="lede">A rule’s deny stays a deny. A step that is only owed can be passed once by you, after two refusals; it is recorded as your decision and stays owed until it is met.</p>
      <p class="fine-print">The boxes in detail: <a href="/decisions.html">how the harness asks</a>. The three layouts this was chosen from: <a href="/harness-ideas.html">Quiet, Workshop and Ledger</a>. It took Workshop’s structured results and Ledger’s way of opening an agent. Not drawn here: a context cut (<a href="{ISSUES}457">#457</a>) and deliver and publish (<a href="{ISSUES}469">#469</a>). The slices that build the rest are on the <a href="{ISSUES}556">tracker</a>.</p>
    </section>
  </main>
"""
page('harness.html', 'Harness screens — Writfold',
     'The final design of the Writfold harness in the terminal: one session from launch to resume, every screen marked built, partial or planned.',
     '/harness.html', harness)

asks = parse((SITE / 'scripts/pages/decisions-scenes.txt').read_text(encoding='utf-8'))
ASK_RFC = 'https://github.com/writfold-dev/writfold/blob/main/docs/rfcs/2026-12-18-operator-decisions.md'
index = ''.join(f'<a href="#{s["id"]}">{escape(s["title"])}</a>' for s in asks)
decisions = f'''  <main id="main" class="wrap" tabindex="-1">
    <section class="hero" aria-labelledby="decisions-title">
      <p class="eyebrow">Harness screens · Design mocks · Planned</p>
      <h1 id="decisions-title">How it will ask.<br><span>What you approve.</span></h1>
      <p class="lede">The box the operator answers, drawn from the <a href="{ASK_RFC}">operator decisions design</a>. None of it is built: these are mocks, and each names the issue that will build it. One box at a time takes the prompt’s place; agent rows stay under the status line. Results and refusals are drawn as in the final design. <a href="/harness.html">The other screens</a>.</p>
    </section>
    <nav class="scenes" aria-label="Screens">{index}</nav>
{chr(10).join(section(n, s) for n, s in enumerate(asks, 1))}
  </main>
'''
page('decisions.html', 'How the harness asks — Writfold',
     'Design mocks of how the Writfold harness asks its operator: a question with options, a permission box for a command outside the sandbox, auto mode, tool roots and a child that asks.',
     '/harness.html', decisions)
