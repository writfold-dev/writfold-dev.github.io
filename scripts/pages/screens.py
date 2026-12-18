"""The final harness screens as one slider, shared by the home page and the screens page.

Data: `harness-scenes.txt`, one block per screen:

    ## id | title | state | issues[ | width][ | shot]
    one-sentence caption
    rows (tone letters, see scripts/term.py)

`state` is built, partial or planned (how much of the screen the product has). The chip says what
the frame IS: a design mock (the default) or, with the trailing `shot` token, a screenshot of the
real app (its rows pasted from a real `writfold-agent --demo` capture; see README). Only a screen
that is at least partly built can be a screenshot.
"""
from html import escape
import re

from build_pages import ISSUES, SITE
from term import rows

KIND = {'mock': 'Design mock', 'shot': 'Screenshot'}


def issues(text):
    return re.sub(r'#(\d+)', rf'<a href="{ISSUES}\1">#\1</a>', escape(text))


def slides(text):
    out = []
    for block in text.strip().split('\n\n## '):
        head, caption, *lines = block.removeprefix('## ').split('\n')
        sid, title, state, status, *extra = (part.strip() for part in head.split('|'))
        kind = 'shot' if 'shot' in extra else 'mock'
        if kind == 'shot' and state == 'planned':
            raise SystemExit(f'{sid}: a planned screen has no real app to photograph')
        width = next((int(x) for x in extra if x.isdigit()), 100)
        out.append({'id': sid, 'title': title, 'state': state, 'status': status, 'kind': kind,
                    'caption': caption, 'lines': lines, 'width': width})
    return out


def chip(kind):
    return f'<span class="kind {kind}">{KIND[kind]}</span>'


def slide(n, s):
    return f"""        <div class="scene" data-scene="{s['id']}">
          <p class="says">{chip(s['kind'])} <span class="state {s['state']}">{s['state']}</span> <b>{n:02} · {escape(s['title'])}.</b> {escape(s['caption'])} <small>{issues(s['status'])}</small></p>
<pre class="t" tabindex="0" style="--w:{s['width']}ch">{rows(s['lines'], s['width'])}</pre>
        </div>"""


scenes = slides((SITE / 'scripts/pages/harness-scenes.txt').read_text(encoding='utf-8'))


def slider(label='The final screens'):
    tabs = ''.join(f'<button role="tab" id="{s["id"]}" aria-selected="{str(n == 1).lower()}" aria-controls="screen"{"" if n == 1 else " tabindex=-1"}>{n:02} {escape(s["title"])}</button>'
                   for n, s in enumerate(scenes, 1))
    return f"""    <section class="mock" id="terminal" aria-label="{label}">
      <div id="demo">
        <div class="toolbar">
          <div class="tabs" hidden role="tablist" aria-label="Screens">{tabs}</div>
          <span class="steps" hidden><button data-step="-1" aria-label="Previous screen">←</button><button data-step="1" aria-label="Next screen">→</button></span>
        </div>
        <div class="window">
          <div class="bar"><span class="lights" aria-hidden="true"><i></i><i></i><i></i></span><span>writfold <span class="dim">—</span> ~/src/harbor</span>
            <button class="icon" hidden id="expand" title="Expand preview" aria-label="Expand preview"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9V4h5m6 0h5v5M4 15v5h5m6 0h5v-5" /></svg></button>
          </div>
          <div id="screen" role="tabpanel" aria-labelledby="{scenes[0]['id']}" tabindex="0">
{chr(10).join(slide(n, s) for n, s in enumerate(scenes, 1))}
          </div>
        </div>
      </div>
    </section>
    <dialog aria-label="Expanded screens"></dialog>"""
