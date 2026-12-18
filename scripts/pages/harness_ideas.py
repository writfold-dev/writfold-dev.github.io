"""Three alternative terminals. Each ## slug | title has a trade-off and three @@ caption frames."""
from html import escape

from build_pages import SITE, page
from term import rows

STEPS = ('Focus', 'Follow', 'Stop')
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
    return '<small>' + ' '.join(links) + '</small>'


def figure(letter, slug, step, frame):
    caption, body = frame.split('\n', 1)
    return f'''      <figure id="{slug}-{step.lower()}">
        <figcaption><span><b>{step}.</b> {escape(caption)}</span>{compare(letter, step)}</figcaption>
        <div class="window"><div class="bar"><span class="lights" aria-hidden="true"><i></i><i></i><i></i></span>writfold — ~/src/harbor</div>
<pre class="t" tabindex="0">{rows(body.splitlines())}</pre></div>
      </figure>'''


def section(letter, slug, title, copy, frames):
    windows = '\n'.join(figure(letter, slug, step, frame) for step, frame in zip(STEPS, frames, strict=True))
    return f'''    <section class="mock" id="{slug}" aria-labelledby="{slug}-title">
      <p class="eyebrow">{letter} / Design mock</p>
      <h2 id="{slug}-title">{title}</h2>
      <p class="lede">{copy}</p>
{windows}
    </section>'''


links = ''.join(f'<a href="#{slug}">{letter} · {title}</a>' for letter, (slug, title, _, _) in ideas.items())
main = f'''  <main id="main" class="wrap ideas" tabindex="-1">
    <section class="hero" aria-labelledby="ideas-title">
      <p class="eyebrow">Harness ideas · Subagent mocks</p>
      <h1 id="ideas-title">One task.<br><span>Three terminals.</span></h1>
      <p class="lede">Harbor’s timeout is changing to 5 ms. The reviewer spots a missing test and sends a note to the tester. Where would you look for it? Compare three alternatives to the <a href="/harness.html#agents">agent picker</a>.</p>
    </section>
    <nav class="scenes" aria-label="Terminal designs">{links}</nav>
    <p class="fine-print key">These are static mocks. Use A, B or C beside a frame to compare the same moment. Opening a view never changes what any agent sees: the tester gets the note with request 3, watched or not. Stopping an agent requires confirmation.</p>
{chr(10).join(section(letter, *idea) for letter, idea in ideas.items())}
  </main>
'''
page('harness-ideas.html', 'Three terminal designs — Writfold',
     'Compare three design mocks for browsing subagents, following their work and seeing mail arrive in the Writfold harness.',
     '/harness-ideas.html', main)
