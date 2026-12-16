"""Interactive design preview and the separately usable, released CLI."""
from build_pages import GUIDE, ISSUES, MILESTONES, ONE_LINER, REL, RELEASED, SITE, VERSION, copy_line, page

terminal = (SITE / 'scripts/pages/terminal.html').read_text(encoding='utf-8')
index = f'''  <main id="main" class="wrap" tabindex="-1">
    <section class="front" aria-labelledby="hero-title">
      <div class="intro">
        <h1 id="hero-title">Pick up where<br>you <em>left off.</em></h1>
        <p>We’re building a coding agent for your terminal. Come back to a fix tomorrow and see what changed, why you chose that approach and which tests still need to run.</p>
        <div class="actions">
          <a class="button primary" href="#terminal"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m4 5 7 7-7 7m9-1h7"/></svg>Try the preview</a>
          <a class="button" href="#what">Get the CLI <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h16m-7-7 7 7-7 7"/></svg></a>
        </div>
      </div>
      <img class="landscape" width="1350" height="758" fetchpriority="high" src="/assets/valley.avif" alt="A steam train crosses a forested valley beneath snowy peaks and a copper sun.">
    </section>
{terminal}
    <section class="chapter" id="tools" aria-labelledby="tools-title">
      <p class="eyebrow">Agent design preview</p>
      <h2 id="tools-title">One fix. Three tools.</h2>
      <p class="lede">Keep typing while the agent works. Open a diff, answer a reviewer or steer the next attempt.</p>
      <div class="layers">
        <article><span>01 / Read</span><h3>Trace the bug.</h3><p>Jump from a failing test to the function that keeps calling itself. See the lines the agent read and what it skipped.</p><a href="/concepts.html#knowledge">Follow the bug →</a></article>
        <article><span>02 / Edit</span><h3>Try both fixes.</h3><p>Review a small patch. Branch from the failing test to try a second approach while another agent reviews the first.</p><a href="/concepts.html#branches">Branch the session →</a></article>
        <article><span>03 / Run</span><h3>Check the patch.</h3><p>Give the agent five tries. Stop when the test passes, then check the patch against your project’s rules.</p><a href="/assurance.html">Inspect the evidence →</a></article>
      </div>
      <a class="button" href="/concepts.html">Take the agent tour →</a>
    </section>
    <section class="chapter" id="what" aria-labelledby="what-title">
      <p class="eyebrow">Available now · Writfold Core</p>
      <h2 id="what-title">Keep the work with your code.</h2>
      <p class="lede">Core powers every session in the <a href="{ISSUES}450">agent design</a>. Use the offline CLI today. Keep decisions, plans and test results in Git, follow a run in <a href="{GUIDE}watch.md">watch</a> or bring it into <a href="/quickstart.html#claude">Claude Code</a> with model-free hooks.</p>
      <div class="install">
        <div><h3>Install Writfold Core</h3><p>Linux x86_64 or WSL2 · <a href="{REL}">{VERSION}</a></p></div>
        <div>{copy_line(ONE_LINER, 'Install Writfold Core')}<p class="fine-print">The <a href="/install.sh">installer</a> asks before adding the plugin. <a href="/quickstart.html">Core quickstart →</a></p></div>
      </div>
    </section>
    <section class="chapter handover" id="resume" aria-labelledby="resume-title">
      <div><p class="eyebrow">Core CLI · Session handover</p><h2 id="resume-title">Back at the keyboard?</h2></div>
      <div>{copy_line('writfold kb resume', 'Read the current run')}<p>See where you stopped and which checks are left. <a href="/quickstart.html#handover">Continue in another clone →</a></p></div>
    </section>
    <p class="release">Core pre-release · {RELEASED} · <a href="{GUIDE}changes.md">Release notes</a> · <a href="/assurance.html#preview">Status</a> · <a href="{MILESTONES}">Roadmap</a></p>
  </main>
'''
page('index.html', 'Writfold — A coding agent for work that spans sessions',
     'Preview the Writfold coding agent. Pick up a fix with the reasons behind it, see what changed and find the tests still due. Install the Core CLI today.', '/', index)
