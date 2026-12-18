"""Each ## slug | title has a trade-off and matching @@ Step | caption frames."""
from html import escape

from build_pages import SITE, page
from term import rows

STEPS = ('Start', 'Refusal', 'Approval', 'Edit', 'Focus', 'Follow', 'Stop', 'Finish')
source = (SITE / 'scripts/pages/harness-ideas.txt').read_text(encoding='utf-8')
ideas = {}
for letter, block in zip('ABC', source.removeprefix('## ').split('\n## '), strict=True):
    intro, *frames = block.strip().split('\n@@ ')
    head, copy = intro.splitlines()
    slug, title = head.split(' | ')
    ideas[letter] = (slug, escape(title), escape(copy), frames)


def compare(current, step):
    links = []
    for letter, (slug, title, _, _) in ideas.items():
        if current == letter:
            links.append(f'<b aria-current="true">{letter}</b>')
        else:
            links.append(f'<a href="#{slug}-{step.lower()}" aria-label="{letter} · {title}: {step}">{letter}</a>')
    links.append('<a href="#layouts" aria-label="All layouts">↑</a>')
    return '<small>' + ' '.join(links) + '</small>'


def figure(letter, slug, step, frame):
    head, body = frame.split('\n', 1)
    label, _, caption = head.partition(' | ')
    if label != step:
        raise ValueError(f'{slug}: expected {step}, got {label}')
    heading = f'<b>{step}.</b> {escape(caption)}' if caption else f'<b>{step}</b>'
    return f'''      <figure id="{slug}-{step.lower()}">
        <figcaption><span>{heading}</span>{compare(letter, step)}</figcaption>
        <div class="window"><div class="bar"><span class="lights" aria-hidden="true"><i></i><i></i><i></i></span>writfold — ~/src/harbor</div>
<pre class="t" tabindex="0">{rows(body.splitlines())}</pre></div>
      </figure>'''


def section(letter, slug, title, copy, frames):
    jumps = ''.join(f'<a href="#{slug}-{step.lower()}">{step}</a>' for step in STEPS)
    windows = '\n'.join(figure(letter, slug, step, frame) for step, frame in zip(STEPS, frames, strict=True))
    return f'''    <section class="mock" id="{slug}" aria-labelledby="{slug}-title">
      <h2 id="{slug}-title">{letter} · {title}</h2>
      <p class="lede">{copy}</p>
      <nav class="scenes" aria-label="{title} frames">{jumps}</nav>
{windows}
    </section>'''


links = ''.join(f'<a href="#{slug}">{letter} · {title}</a>' for letter, (slug, title, _, _) in ideas.items())
main = f'''  <main id="main" class="wrap ideas" tabindex="-1">
    <section class="hero" aria-labelledby="ideas-title">
      <p class="eyebrow">Harness ideas · Static mocks</p>
      <h1 id="ideas-title">One palette.<br><span>Three layouts.</span></h1>
      <p class="lede">Follow Harbor’s timeout change from launch to the last check. Use A, B or C beside any frame to compare the same moment. <a href="/harness.html">Original screens</a></p>
    </section>
    <nav class="scenes" id="layouts" aria-label="Terminal layouts">{links}</nav>
    <p class="fine-print key">Opening a view never changes what an agent sees. Mail arrives with the tester’s third request, watched or not. Typing cannot approve an edit.</p>
{chr(10).join(section(letter, *idea) for letter, idea in ideas.items())}
  </main>
'''
page('harness-ideas.html', 'Three terminal designs — Writfold',
     'Compare Quiet, Workshop and Ledger: three layouts for the same Writfold session, from a refused edit through approval, subagent mail and completion.',
     '/harness-ideas.html', main)
