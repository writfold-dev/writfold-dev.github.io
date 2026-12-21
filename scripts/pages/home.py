"""The home page: what Writfold is, the install line, three cards and real frames of the harness."""
from build_pages import DOCS, GUIDE, ONE_LINER, REL, RELEASED, VERSION, copy_line, page

from pages.screens import slider

index = f'''  <main id="main" class="wrap" tabindex="-1">
    <section class="front" aria-labelledby="hero-title">
      <div class="intro">
        <h1 id="hero-title">An agent that<br>can’t skip <em>the checks.</em></h1>
        <p>Writfold keeps your project’s decisions, plans and test results in Git, and makes your coding agent follow them. If a step was skipped, the agent is told what’s missing and what to run next.</p>
        <div class="install-hero">
          {copy_line(ONE_LINER, 'Install Writfold and its terminal agent')}
          <p class="fine-print">Linux x86_64 or WSL2 · <a href="{REL}">{VERSION}</a> · then run <code>writfold</code> and type <code>/login</code>. <a href="/quickstart.html">Get started →</a></p>
        </div>
      </div>
      <img class="landscape" width="1350" height="758" fetchpriority="high" src="/assets/valley.avif" alt="A steam train crosses a forested valley beneath snowy peaks and a copper sun.">
    </section>
    <section class="chapter" id="what" aria-labelledby="what-title">
      <p class="eyebrow">What you get</p>
      <h2 id="what-title">Three pieces. Use any of them.</h2>
      <div class="layers">
        <article><span>01 / Core CLI</span><h3>Works on its own.</h3><p>A small offline command, <code>writfold</code>, that keeps notes, plans and test results next to your code. Your agent can call it from any shell, or let it guard <a href="/quickstart.html#core">Claude Code</a> through hooks.</p><a href="/quickstart.html#core">Try Core →</a></article>
        <article><span>02 / Terminal agent</span><h3>One that follows your rules.</h3><p>A coding agent for your terminal, built on Core. Every tool call is checked before it runs. A refusal names the rule and the one command that fixes it. Works with OpenAI.</p><a href="/quickstart.html#harness">Start it →</a></article>
        <article><span>03 / Evidence</span><h3>Check it yourself.</h3><p>“Tests passed” is recorded as a receipt for the exact files it covered. Change one of them and the result goes stale. The decision code is proved in Lean and model-checked.</p><a href="/how-it-works.html">See how →</a></article>
      </div>
    </section>
{slider()}
    <p class="release">{VERSION} · {RELEASED} · <a href="{GUIDE}changes.md">Release notes</a> · <a href="{DOCS}">Docs</a></p>
  </main>
'''
page('index.html', 'Writfold — An agent that can’t skip the checks',
     'Writfold keeps decisions, plans and test results in Git and makes your coding agent follow them. Install the CLI and the terminal agent with one command.', '/', index)
