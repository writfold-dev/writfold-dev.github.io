"""Real frames from `writfold-agent --demo`, as the home page's slider.

Data: `scenes.txt`, one block per frame:

    ## id | title
    one-sentence caption
    rows (tone letters, see scripts/term.py)

Each block is pasted from a capture of the real app (see README, "Refreshing a frame").
"""
from html import escape

from build_pages import SITE
from term import rows


def slides(text):
    out = []
    for block in text.strip().split('\n\n## '):
        head, caption, *lines = block.removeprefix('## ').split('\n')
        sid, title = (part.strip() for part in head.split('|'))
        out.append({'id': sid, 'title': title, 'caption': caption, 'lines': lines})
    return out


def slide(n, s):
    return f"""        <div class="scene" data-scene="{s['id']}">
          <p class="says"><b>{escape(s['title'])}.</b> {escape(s['caption'])}</p>
<pre class="t" tabindex="0" style="--w:100ch">{rows(s['lines'], 100)}</pre>
        </div>"""


scenes = slides((SITE / 'scripts/pages/scenes.txt').read_text(encoding='utf-8'))


def slider():
    tabs = ''.join(f'<button role="tab" id="{s["id"]}" aria-selected="{str(n == 1).lower()}" aria-controls="screen"{"" if n == 1 else " tabindex=-1"}>{escape(s["title"])}</button>'
                   for n, s in enumerate(scenes, 1))
    return f"""    <section class="mock" id="terminal" aria-label="The harness in use">
      <div id="demo">
        <div class="toolbar">
          <div class="tabs" hidden role="tablist" aria-label="Screens">{tabs}</div>
          <span class="steps" hidden><button data-step="-1" aria-label="Previous screen">←</button><button data-step="1" aria-label="Next screen">→</button></span>
        </div>
        <div class="window">
          <div class="bar"><span class="lights" aria-hidden="true"><i></i><i></i><i></i></span><span>writfold <span class="dim">—</span> ~/src/harbor</span>
            <button class="icon" hidden id="expand" title="Expand" aria-label="Expand"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9V4h5m6 0h5v5M4 15v5h5m6 0h5v-5" /></svg></button>
          </div>
          <div id="screen" role="tabpanel" aria-labelledby="{scenes[0]['id']}" tabindex="0">
{chr(10).join(slide(n, s) for n, s in enumerate(scenes, 1))}
          </div>
        </div>
      </div>
    </section>
    <dialog aria-label="Expanded view"></dialog>"""
