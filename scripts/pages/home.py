"""The harness screens as the hero slider, and the separately usable, released CLI."""
from build_pages import GUIDE, ISSUES, MILESTONES, ONE_LINER, REL, RELEASED, SITE, VERSION, copy_line, page

from pages.screens import chip, scenes, slider

shots = sum(s['kind'] == 'shot' for s in scenes)
SHOTS = (f'{shots} of the {len(scenes)} screens are {chip("shot")}, the rest {chip("mock")}.' if shots else
         f'All {len(scenes)} screens are {chip("mock")}: drawn from the design, not captured.')
index = f'''  <main id="main" class="wrap" tabindex="-1">
    <section class="front" aria-labelledby="hero-title">
      <div class="intro">
        <h1 id="hero-title">An agent that<br>can’t skip <em>the rules.</em></h1>
        <p>Writfold keeps your project’s decisions, plans and test results in Git. We’re building a terminal agent that checks them at every step, so a skipped requirement becomes a refusal that names the fix. The harness is a design in progress: every frame below is marked a design mock or a screenshot of the real app.</p>
        <div class="actions">
          <a class="button primary" href="#terminal"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m4 5 7 7-7 7m9-1h7"/></svg>See the screens</a>
          <a class="button" href="#what">Get the CLI <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h16m-7-7 7 7-7 7"/></svg></a>
        </div>
      </div>
      <img class="landscape" width="1350" height="758" fetchpriority="high" src="/assets/valley.avif" alt="A steam train crosses a forested valley beneath snowy peaks and a copper sun.">
    </section>
{slider()}
    <section class="chapter" id="tools" aria-labelledby="tools-title">
      <p class="eyebrow">Harness · Preview</p>
      <h2 id="tools-title">Few tools. One path.</h2>
      <p class="lede">{SHOTS} Nothing above calls a provider or reads your project. The screens come from the <a href="/harness.html">decided design</a>; a screen becomes a screenshot only when the real app draws it.</p>
      <div class="layers">
        <article><span>01 / Receipts</span><h3>Results say what they covered.</h3><p>Six tools: read, search, edit, run, kb and skill. Each answer ends in a coverage, source and record trailer, the words Core’s receipts already use.</p><a href="/concepts.html#knowledge">Follow a read →</a></article>
        <article><span>02 / Policy</span><h3>Seventeen places to say no.</h3><p>Your rules, plans and delivery modes are checked from session start to session end. A pass prints nothing. A refusal ends in one <code>next:</code> line. A check that can’t answer is a refusal.</p><a href="/concepts.html#execution">See a refusal →</a></article>
        <article><span>03 / Proof</span><h3>The turn is proved.</h3><p>The rule for what a turn may do next is proved in Lean over the Rust. That proof is on a pull request, not in a release.</p><a href="/assurance.html#boundary">Where proof ends →</a></article>
      </div>
      <p class="fine-print">Planned: real model providers, flows for your own way of working, subagent mail and Vim motions. Code Mode is set aside. Written in Rust, with no plugins. Latency budgets are targets, not measurements. <a href="/concepts.html">Take the tour →</a> · <a href="/harness.html">See every screen →</a></p>
    </section>
    <section class="chapter" id="what" aria-labelledby="what-title">
      <p class="eyebrow">Available now · Writfold Core</p>
      <h2 id="what-title">Core works on its own.</h2>
      <p class="lede">The harness builds on Core. Core never needs the harness. Use the offline CLI today. Keep decisions, plans and test results in Git and bring them into <a href="/quickstart.html#claude">Claude Code</a> with model-free hooks. Hooks are a guard there, not enforcement.</p>
      <div class="install">
        <div><h3>Install Writfold Core</h3><p>Linux x86_64 or WSL2 · <a href="{REL}">{VERSION}</a></p></div>
        <div>{copy_line(ONE_LINER, 'Install Writfold Core')}<p class="fine-print">The <a href="/install.sh">installer</a> asks before adding the plugin. <a href="/quickstart.html">Core quickstart →</a></p></div>
      </div>
    </section>
    <section class="chapter handover" id="handover" aria-labelledby="handover-title">
      <div><p class="eyebrow">Core CLI · Session handover</p><h2 id="handover-title">Back at the keyboard?</h2></div>
      <div>{copy_line('writfold kb resume', 'Read the current run')}<p>See where you stopped and which checks are left. <a href="/quickstart.html#handover">Continue in another clone →</a></p></div>
    </section>
    <p class="release">Core pre-release · {RELEASED} · <a href="{GUIDE}changes.md">Release notes</a> · <a href="/assurance.html#preview">Status</a> · <a href="{MILESTONES}">Roadmap</a></p>
  </main>
'''
page('index.html', 'Writfold — An agent that can’t skip your rules',
     'The Writfold harness, screen by screen: receipts on every tool result and policy checked at every step. Design mocks and screenshots are marked. Core, the offline CLI, installs today.', '/', index)
