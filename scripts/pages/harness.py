"""Terminal mocks of the harness, scene by scene, each marked built or planned.

The scenes are `harness-scenes.txt`: `## id | title | built/partial/planned | status`,
a caption, then frames (`@@ bar title | label`, an optional `> ` sentence, and rows).
A row is a tone letter, a space and the text: p plain, c call, g receipt, r refusal,
y next, d dim, h host block; `=` is a rule and `~` a note that is not terminal output.
Rows wrap at 100 cells under their gutter, as the harness lays them out.
"""
from html import escape
import re

from build_pages import ISSUES, SITE, page

WIDTH = 100
TONES = {'p': '', 'c': 'cy', 'g': 'green', 'r': 'red', 'y': 'warm', 'd': 'dim', 'h': 'host'}
GUTTER = re.compile(r'^\s*(?:[⎿●◆✗❯·○?+] )?')
CHILD = re.compile(r'^\w+ │ ')


def wrap(text, width=WIDTH):
    """Greedy rows of at most `width` cells; later rows sit under the first row's gutter."""
    child = CHILD.match(text)
    if child:
        return [child.group() + row for row in wrap(text[child.end():], width - child.end())]
    if len(text) <= width:
        return [text]
    indent = ' ' * GUTTER.match(text).end()
    rows, row, first = [], '', True
    for word in text.split(' '):
        if first:
            row, first = word, False
        elif row.strip() and len(row) + 1 + len(word) > width:
            rows.append(row)
            row = indent + word
        else:
            row += ' ' + word
    return rows + [row]


def rows(lines):
    out = []
    for line in lines:
        tone, text = line[:1], line[2:]
        if tone == '=':
            out.append(f'<span class="dim">{"─" * WIDTH}</span>')
        elif tone == '~':
            out.append(f'<span class="note">── {escape(text)} {"─" * max(2, WIDTH - len(text) - 4)}</span>')
        elif not line:
            out.append('')
        else:
            if tone not in TONES:
                raise SystemExit(f'harness-scenes.txt: unknown tone in {line!r}')
            cls = TONES[tone]
            for row in wrap(text):
                if len(row) > WIDTH:
                    raise SystemExit(f'harness-scenes.txt: a row that cannot wrap is over {WIDTH} cells: {row!r}')
                out.append(f'<span class="{cls}">{escape(row)}</span>' if cls else escape(row))
    return '\n'.join(out)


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
      <p class="lede">Ten screens of the Writfold harness, drawn from its <a href="{RFC}direction.md">direction</a> and <a href="{RFC}machinery.md">machinery</a> designs in the glyphs, colours and footer of today’s scripted demo. They are mocks, not captures, except where a frame says it is the demo’s own output. No model, project or command ran.</p>
    </section>
    <nav class="scenes" aria-label="Screens">{index}</nav>
    <p class="fine-print key"><span class="state built">built</span> matches code on the product’s main branch today. <span class="state partial">partial</span> mixes both, frame by frame. <span class="state planned">planned</span> names the issue that will build it. Lines marked ◆ are the harness acting on its own; that mark is a proposal. harbor is an invented project.</p>
{chr(10).join(section(n, s) for n, s in enumerate(scenes, 1))}
    <section class="mock" id="before" aria-labelledby="before-title">
      <p class="eyebrow">From the first preview</p>
      <h2 id="before-title">What was kept.</h2>
      <p class="lede">The first preview on this site was drawn before the design existed. These screens keep its window, its palette and its agent rows. They drop its boxed status line, run-budget meter, fold-out tool rows, session tree and loops: none of them is in the design, and the footer and the Ctrl+O pager that replaced them are built. <a href="/#terminal">The home page preview</a> is the demo’s real output.</p>
    </section>
  </main>
'''
page('harness.html', 'Harness screens — Writfold',
     'Design mocks of the Writfold harness in the terminal: session start, refusals, receipts, subagents, contained runs, the pager and resume, each marked built or planned.',
     '/harness.html', harness)
