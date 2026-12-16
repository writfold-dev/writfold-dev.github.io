"""Interactive design preview and the separately usable, released CLI."""
from build_pages import GUIDE, MILESTONES, ONE_LINER, REL, RELEASED, SITE, VERSION, copy_line, page

terminal = (SITE / 'scripts/pages/terminal.html').read_text(encoding='utf-8')
index = f'''  <main id="main" class="wrap" tabindex="-1">
    <section class="front" aria-labelledby="hero-title">
      <div class="intro">
        <h1 id="hero-title">A coding agent<br>with a <em>memory.</em></h1>
        <p>We’re building a Rust terminal where agents can review a fix together, try a different approach and pick up where the last session left off.</p>
        <div class="actions">
          <a class="button primary" href="#terminal"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m4 5 7 7-7 7m9-1h7"/></svg>Try the preview</a>
          <a class="button" href="#what">Get the CLI <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h16m-7-7 7 7-7 7"/></svg></a>
        </div>
      </div>
      <img class="landscape" width="1350" height="758" fetchpriority="high" src="/assets/valley.avif" alt="A steam train crosses a forested valley beneath snowy peaks and a copper sun.">
    </section>
{terminal}
    <section class="chapter" id="what" aria-labelledby="what-title">
      <p class="eyebrow">Available now · Writfold Core</p>
      <h2 id="what-title">Keep your agent. Give it a memory.</h2>
      <p class="lede">The terminal is a <a href="{MILESTONES}">design preview</a>. Today’s release includes the <code>writfold</code> CLI, <a href="{GUIDE}watch.md">watch</a> and <a href="{GUIDE}hooks.md">Claude Code hooks</a>. Keep decisions, plans and check results in Git without a server or another model.</p>
      <div class="layers">
        <article><span>01 / Knowledge</span><h3>Why this fix?</h3><p>Look up the decision that ruled out a previous approach. Follow the citation to its source and see if it changed.</p><a href="/concepts.html#knowledge">Explore the KB →</a></article>
        <article><span>02 / Evidence</span><h3>Does it still pass?</h3><p>Trace a completed step to the check that let it advance. If a covered file changes, the old pass goes stale.</p><a href="/concepts.html#evidence">Inspect a receipt →</a></article>
        <article><span>03 / Continuity</span><h3>What’s next?</h3><p>Share the run with the code. From a fresh clone, read the last checkpoint and see which checks you still owe.</p><a href="/quickstart.html#handover">Hand over a run →</a></article>
      </div>
      <div class="install">
        <div><h3>Install the CLI</h3><p>Linux x86_64 or WSL2 · <a href="{REL}">{VERSION}</a></p></div>
        <div>{copy_line(ONE_LINER, 'Install the Writfold CLI')}<p class="fine-print">The <a href="/install.sh">installer</a> shows its plan and asks before touching <code>~/.claude</code>. <a href="/quickstart.html">Quickstart →</a></p></div>
      </div>
    </section>
    <section class="chapter handover" id="resume" aria-labelledby="resume-title">
      <div><p class="eyebrow">Session handover</p><h2 id="resume-title">Back at the keyboard?</h2></div>
      <div>{copy_line('writfold kb resume', 'Read the current run')}<p>Recover the work without replaying the conversation. <a href="/assurance.html">See what Writfold can verify →</a></p></div>
    </section>
    <p class="release">CLI preview · {RELEASED} · <a href="{GUIDE}changes.md">Release notes</a> · <a href="/assurance.html#preview">Status</a> · <a href="{MILESTONES}">Roadmap</a></p>
  </main>
'''
page('index.html', 'Writfold — A coding agent with a memory',
     'Explore the Writfold terminal design and use the Git-backed CLI today to keep project decisions, plans and evidence across coding sessions.', '/', index)
