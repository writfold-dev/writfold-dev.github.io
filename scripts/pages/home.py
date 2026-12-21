"""The home page: what Writfold is, the install line, one real screenshot of the harness, three points."""
from build_pages import DOCS, GUIDE, ONE_LINER, REL, RELEASED, VERSION, copy_line, page
from term import rows

from build_pages import SITE

SHOT = (SITE / 'scripts/pages/shot.txt').read_text(encoding='utf-8').rstrip('\n').split('\n')

index = f'''  <main id="main" class="wrap" tabindex="-1">
    <section class="front" aria-labelledby="hero-title">
      <div class="intro">
        <h1 id="hero-title">An agent that<br>can’t skip <em>the checks.</em></h1>
        <p>Writfold keeps your project’s decisions, plans and test results in Git, and makes your coding agent follow them.</p>
        <div class="install-hero">
          {copy_line(ONE_LINER, 'Install Writfold and its terminal agent')}
          <p class="fine-print">Linux x86_64 or WSL2 · <a href="{REL}">{VERSION}</a>. Then run <code>writfold</code> and type <code>/login</code>.</p>
        </div>
      </div>
      <img class="landscape" width="1350" height="758" fetchpriority="high" src="/assets/valley.avif" alt="A steam train crosses a forested valley beneath snowy peaks and a copper sun.">
    </section>
    <figure class="shot">
      <div class="window">
        <div class="bar"><span class="lights" aria-hidden="true"><i></i><i></i><i></i></span><span>writfold <span class="dim">—</span> ~/src/harbor</span></div>
        <pre class="t" tabindex="0" aria-label="Terminal output from writfold-agent --demo" style="--w:120ch">{rows(SHOT, 120)}</pre>
      </div>
      <figcaption>The agent says it’s done. Writfold refuses until the unit tests pass, then lets the turn end. Captured from <code>writfold-agent --demo</code>.</figcaption>
    </figure>
    <ul class="points">
      <li>Plans, gates and rules are plain files, committed with your code.</li>
      <li>A refusal names the rule and the one command that fixes it.</li>
      <li>A passing test is recorded for the exact files it covered, and goes stale when one changes.</li>
    </ul>
    <p class="links"><a href="/quickstart.html">Get started</a> <a href="/how-it-works.html">How it works</a> <a href="https://github.com/writfold-dev/writfold">GitHub</a></p>
    <p class="release">{VERSION} · {RELEASED} · <a href="{GUIDE}changes.md">Release notes</a> · <a href="{DOCS}">Docs</a></p>
  </main>
'''
page('index.html', 'Writfold: an agent that can’t skip the checks',
     'Writfold keeps decisions, plans and test results in Git and makes your coding agent follow them. Install the CLI and the terminal agent with one command.', '/', index)
