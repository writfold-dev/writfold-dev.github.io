"""Each @@ step has three ## transcripts and one shared ending, including the prompt.
A caption on a view overrides the step caption. In ## Shared, > holds the draft;
## Same as Focus reuses that step's entire ending when opening the child.
"""
from html import escape

from build_pages import SITE, page
from term import rows

source = (SITE / 'scripts/pages/harness-ideas.txt').read_text(encoding='utf-8')
intro, *scenes = source.strip().split('\n@@ ')
ideas = {}
for letter, block in zip('ABC', intro.removeprefix('## ').split('\n## '), strict=True):
    head, copy = block.splitlines()
    slug, title, mode = head.split(' | ')
    ideas[letter] = (slug, escape(title), escape(mode), escape(copy))


def shared_rows(text):
    lines = text.splitlines()
    prompt = next(n for n, line in enumerate(lines) if line.startswith('>'))
    draft = escape(lines[prompt][1:].lstrip())
    footer = lines[prompt + 1:]
    if [line[:1] for line in footer] != ['s', 't'] + ['a'] * (len(footer) - 2):
        raise ValueError('Expected two status rows, then only agent rows')
    band = f'<span class=u><i class=am>❯ To main</i><i class=f> │ </i>{draft}</span>'
    return rows(lines[:prompt]) + band + rows(footer)


steps = {}
endings = {}
for scene in scenes:
    head, *views, shared = scene.strip().split('\n## ')
    step, _, summary = head.partition(' | ')
    name, _, ending = shared.partition('\n')
    endings[step] = shared_rows(ending) if name == 'Shared' else endings[name.removeprefix('Same as ')]
    steps[step] = {}
    for letter, view in zip(ideas, views, strict=True):
        head, transcript = view.split('\n', 1)
        label, _, caption = head.partition(' | ')
        if label != letter:
            raise ValueError(f'{step}: expected {letter}, got {label}')
        steps[step][letter] = (escape(caption or summary), rows(transcript.splitlines()) + endings[step])


def compare(current, step):
    links = []
    for letter, (slug, title, _, _) in ideas.items():
        if current == letter:
            links.append(f'<b aria-current="true">{letter}</b>')
        else:
            links.append(f'<a href="#{slug}-{step.lower()}" aria-label="{letter} · {title}: {step}">{letter}</a>')
    links.append('<a href="#layouts" aria-label="All layouts">↑</a>')
    return f'<small>{ideas[current][1]} ' + ''.join(links) + '</small>'


def figure(letter, slug, step):
    caption, body = steps[step][letter]
    return f'''      <figure id="{slug}-{step.lower()}">
        <figcaption><span><b>{step}</b> {caption}</span>{compare(letter, step)}</figcaption>
        <div class="window"><div class="bar"><span class="lights" aria-hidden="true"><i></i><i></i><i></i></span>~/src/harbor</div>
<pre class="t" tabindex="0">{body}</pre></div>
      </figure>'''


def section(letter, slug, title, mode, copy):
    jumps = ''.join(f'<a href="#{slug}-{step.lower()}">{step}</a>' for step in steps)
    windows = '\n'.join(figure(letter, slug, step) for step in steps)
    return f'''    <section class="mock" id="{slug}" aria-labelledby="{slug}-title">
      <h2 id="{slug}-title">{letter} · {title} <span>{mode}</span></h2>
      <p class="lede">{copy}</p>
      <nav class="scenes" aria-label="{title} frames">{jumps}</nav>
{windows}
    </section>'''


links = ''.join(f'<a href="#{slug}">{letter} · {mode}</a>' for letter, (slug, _, mode, _) in ideas.items())
main = f'''  <main id="main" class="wrap ideas" tabindex="-1">
    <section class="hero" aria-labelledby="ideas-title">
      <p class="eyebrow">Harness ideas · Archive</p>
      <h1 id="ideas-title">One session.<br><span>Three views.</span></h1>
      <p class="lede">Follow Harbor’s timeout fix or <a href="#fold-follow">compare agent views</a>. Choose A, B or C beside any frame. An archive: <a href="/harness.html">the final design</a> took B’s results and C’s switching.</p>
    </section>
    <nav class="scenes" id="layouts" aria-label="Terminal layouts">{links}</nav>
    <p class="fine-print key">The prompt, status and agents stay in place. Opening a view never changes what agents see. Mail arrives with the recipient’s next request. Token counts and interactive approvals are proposals. Ctrl+O shows full receipts.</p>
{chr(10).join(section(letter, *idea) for letter, idea in ideas.items())}
  </main>
'''
page('harness-ideas.html', 'Three terminal designs — Writfold',
     'Compare Quiet, Workshop and Ledger: three views of the same Writfold session, from a refused edit through approval, subagent mail and completion.',
     '/harness-ideas.html', main)
