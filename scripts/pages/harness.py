"""Terminal mocks of the harness, scene by scene, each marked built or planned.

The scenes are `harness-scenes.txt`: `## id | title | built/partial/planned | status`,
a caption, then frames (`@@ bar title | label`, an optional `> ` sentence, and rows).
The rows are painted by `scripts/term.py`, which documents their tone letters.
"""
from html import escape
import re

from build_pages import ISSUES, SITE, page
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


def issues(text):
    return re.sub(r'#(\d+)', rf'<a href="{ISSUES}\1">#\1</a>', escape(text))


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


scenes = parse((SITE / 'scripts/pages/harness-scenes.txt').read_text(encoding='utf-8'))
RFC = 'https://github.com/writfold-dev/writfold/blob/main/docs/rfcs/2026-12-18-harness-'
index = ''.join(f'<a href="#{s["id"]}">{escape(s["title"])} <span class="state {s["state"]}">{s["state"]}</span></a>' for s in scenes)
harness = f'''  <main id="main" class="wrap" tabindex="-1">
    <section class="hero" aria-labelledby="harness-title">
      <p class="eyebrow">Harness screens · Design mocks</p>
      <h1 id="harness-title">How it will look.<br><span>What is built.</span></h1>
      <p class="lede">Ten screens of the Writfold harness, drawn from its <a href="{RFC}direction.md">direction</a> and <a href="{RFC}machinery.md">machinery</a> designs in the glyphs of today’s scripted demo. They are mocks, not captures, except where a frame says it is the demo’s own output. No model, project or command ran.</p>
    </section>
    <nav class="scenes" aria-label="Screens">{index}<a href="/decisions.html">Decisions <span class="state planned">planned</span></a></nav>
    <p class="fine-print key"><span class="state built">built</span> matches code on the product’s main branch today. <span class="state partial">partial</span> mixes both, frame by frame. <span class="state planned">planned</span> names the issue that will build it. Proposals, not yet decided: the ◆ on lines the harness wrote itself, the call head above a refusal, the boxed status line and every colour. Today’s renderer paints whole rows in six terminal tones. harbor is an invented project.</p>
{chr(10).join(section(n, s) for n, s in enumerate(scenes, 1))}
    <section class="mock" id="before" aria-labelledby="before-title">
      <p class="eyebrow">From the first preview</p>
      <h2 id="before-title">What came back.</h2>
      <p class="lede">The first preview on this site was drawn before the design existed. Its highlighted prompt, boxed status line, agent rows and window are back, in a warmer terminal palette. Its run-budget meter became the context meter. Its fold-out tool rows, session tree and loops stay out: the Ctrl+O pager is built and the other two are not in the design. <a href="/#terminal">The home page preview</a> is the demo’s real output.</p>
    </section>
  </main>
'''
page('harness.html', 'Harness screens — Writfold',
     'Design mocks of the Writfold harness in the terminal: session start, refusals, receipts, subagents, contained runs, the pager and resume, each marked built or planned.',
     '/harness.html', harness)

asks = parse((SITE / 'scripts/pages/decisions-scenes.txt').read_text(encoding='utf-8'))
ASK_RFC = 'https://github.com/writfold-dev/writfold/blob/main/docs/rfcs/2026-12-18-operator-decisions.md'
index = ''.join(f'<a href="#{s["id"]}">{escape(s["title"])}</a>' for s in asks)
decisions = f'''  <main id="main" class="wrap" tabindex="-1">
    <section class="hero" aria-labelledby="decisions-title">
      <p class="eyebrow">Harness screens · Design mocks · Planned</p>
      <h1 id="decisions-title">How it will ask.<br><span>What you approve.</span></h1>
      <p class="lede">The box the operator answers, drawn from the <a href="{ASK_RFC}">operator decisions design</a>. None of it is built: these are mocks, and each names the issue that will build it. One box at a time takes the prompt’s place; agent rows stay under the status line. <a href="/harness.html">The other screens</a>.</p>
    </section>
    <nav class="scenes" aria-label="Screens">{index}</nav>
{chr(10).join(section(n, s) for n, s in enumerate(asks, 1))}
  </main>
'''
page('decisions.html', 'How the harness asks — Writfold',
     'Design mocks of how the Writfold harness asks its operator: a question with options, a permission box for a command outside the sandbox, auto mode, tool roots and a child that asks.',
     '/harness.html', decisions)
