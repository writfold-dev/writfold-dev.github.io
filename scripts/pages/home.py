"""The home page: what Writfold is, the install line, one real screenshot of the harness, three facts."""
from build_pages import ONE_LINER, REL, SITE, VERSION, copy_line, page
from term import rows

SHOT = (SITE / 'scripts/pages/shot.ansi').read_text(encoding='utf-8')

index = f'''  <main id="main" class="wrap home" tabindex="-1">
    <section class="front" aria-labelledby="hero-title">
      <div class="intro">
        <h1 id="hero-title">An agent that <br>can’t skip <br><em>the checks.</em></h1>
        <p class="lede">Writfold keeps decisions, plans and test results in Git. Your coding agent has to pass the checks you set before it can finish.</p>
        {copy_line(ONE_LINER, 'Install Writfold and its terminal agent')}
        <p class="fine-print">Linux x86_64 and WSL2 · <a class="version" href="{REL}">{VERSION}</a></p>
        <div class="actions"><a class="button" href="/quickstart.html">Get started</a><a href="/how-it-works.html">How it works <span aria-hidden="true">→</span></a></div>
      </div>
      <img class="landscape" width="1296" height="680" fetchpriority="high" src="/assets/valley.avif" alt="A steam train crosses a forested valley beneath snowy peaks and a copper sun.">
    </section>
    <figure class="shot">
      <div class="window">
        <div class="bar"><span class="lights" aria-hidden="true"><i></i><i></i><i></i></span><span>writfold-agent --demo</span></div>
        <pre class="t" tabindex="0" role="region" aria-label="The terminal agent. It says it is done, is refused because the gate unit is still open, and runs the unit tests: 144 passed.">{rows(SHOT)}</pre>
      </div>
      <figcaption>The agent says it’s done. Writfold refuses until the unit tests pass, then lets the turn end.</figcaption>
    </figure>
    <section class="facts" aria-label="What that rests on">
      <div><h2>Rules are files</h2><p>Plans, gates and rules are plain files, committed with your code.</p></div>
      <div><h2>A clear next step</h2><p>It names the rule and the one command that fixes it.</p></div>
      <div><h2>Results go stale</h2><p>A passing test is recorded for the exact files it covered. Change one and it no longer counts.</p></div>
    </section>
  </main>
'''
page('index.html', 'Writfold: an agent that can’t skip the checks',
     'Writfold keeps decisions, plans and test results in Git and makes your coding agent follow them. Install the CLI and the terminal agent with one command.', '/', index)
