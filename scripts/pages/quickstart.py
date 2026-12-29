"""Install, start the harness, then a real change in Core across two clones."""
from build_pages import CORE_ONLY, ONE_LINER, DRY_RUN, REL, VERSION, chapter, copy_line, guide, page
from diagrams import route

EXAMPLES = 'https://github.com/writfold-dev/writfold-dev.github.io/blob/main/scripts/examples/'
OUTPUT = EXAMPLES + 'story/output/'


def command(text):
    return copy_line(text, text)


quickstart = f'''  <main id="main" class="wrap" tabindex="-1">
    <section class="hero" aria-labelledby="qs-title">
      <h1 id="qs-title">Install it.<br><span>Run it.</span></h1>
      <p class="lede">One command installs Writfold and its terminal agent. Then start the agent, or use the CLI by itself in any Git repository.</p>
    </section>
    {route(('install', 'Install', 'install'), ('harness', 'Agent', 'run'), ('core', 'CLI', 'read'), ('walkthrough', 'Walkthrough', 'share'))}
{chapter('install', 'Install', 'One command.', f'''<p>For Linux x86_64 and WSL2; this is <a class="version" href="{REL}">{VERSION}</a>. The <a href="/install.sh">installer</a> checks every download against its checksum, then puts <code>writfold</code> and <code>writfold-agent</code> in <code>~/.local/bin</code>. No sudo.</p>
        {copy_line(ONE_LINER, 'Install Writfold and its terminal agent')}
        <details class="manual"><summary>Other ways to install</summary>
          <p>Want to see the plan first?</p>
          {copy_line(DRY_RUN, 'Preview installation')}
          <p>Only the CLI, without the agent:</p>
          {copy_line(CORE_ONLY, 'Install the CLI only')}
          <p>Add <code>--crawl</code> for <code>writfold-crawl</code>, which saves web pages as snapshots your notes can cite. See the {guide('install', 'install guide')} for manual setup.</p>
        </details>''')}
{chapter('harness', 'Agent', 'Start it.', f'''<p>Run it and sign in from inside:</p>
        {command('writfold')}
        <p>Type <code>/login</code> and choose ChatGPT. Your browser opens, you approve, and the agent uses your ChatGPT plan. Have an API key instead? Choose that in <code>/login</code>, or set <code>OPENAI_API_KEY</code> before you start.</p>
        <p>Your notes live in <code>~/kb</code>, created on first start; a project can keep them somewhere else, see the {guide('harness', 'harness guide')}. Inside a session, cycle approval modes with <code>Shift+Tab</code>, inspect available tools with <code>/tools</code>, run background tasks, or spawn subagents in their own Git worktrees.</p>
        <p>Not ready to sign in? Play a scripted session. It reads nothing of yours and calls no model:</p>
        {command('writfold-agent --demo')}
        <p>Rules, plans and checks are the files you give Core, so the agent follows what your project already says. <a href="/how-it-works.html">How that works</a></p>''')}
{chapter('core', 'CLI', 'Use it on its own.', f'''<p>In your own Git repository, set up the project’s notes. This commits nothing.</p>
        {command('writfold kb init')}
        <p>Check whether cited lines moved with <code>writfold kb stale</code>, print a project’s {guide('vocabulary', 'vocabulary')} on one page with <code>writfold kb vocab fmt --stdout</code> ({guide('vocabulary-language', 'syntax')}), or share a knowledge base across machines with <code>writfold kb sync</code>.</p>
        <details id="claude" class="sample" open>
          <summary>Using Claude Code?</summary>
          <p>The installer asks before adding the plugin. Its {guide('hooks', 'hooks')} bring your project brief, last checkpoint and unfinished checks into each session, and restore your place when Claude shortens a long conversation. The hooks never call a model. They guard the calls Claude Code shows them; they are not a lock.</p>
        </details>''')}
{chapter('walkthrough', 'Walkthrough', 'A real change, across two clones.', f'''<p>A small Rust service, <strong>Harbor</strong>. These commands are highlights from a <a href="{EXAMPLES}story-demo.sh">runnable demo</a>, not a script for an empty repository.</p>
        <h3>Find the decision.</h3>
        <p>A reviewer wants to batch ledger writes. Check the sources, then ask why.</p>
        {command('writfold kb stale')}
        {command('writfold kb why "batch writes"')}
        <p>The decision sets a goal: replay in under a minute. The <a href="{OUTPUT}recover.site.txt">citation moved</a> when someone added a comment, so Writfold says so.</p>
        <h3>Change one line, run the check.</h3>
        <p>Start a run, give it Harbor’s <a href="{EXAMPLES}story/harbor/.writfold/plans/change.toml">change plan</a>, and change <code>BATCH</code> from 1 to 500 in <code>src/ledger.rs</code>.</p>
        {command('writfold kb checkpoint --new-run --project harbor --task "Batch ledger writes" --note "harbor-api writes the ledger itself, 500 rows a transaction."')}
        {command('writfold kb plan set change')}
        {command('writfold kb gate run unit')}
        {command('writfold kb plan advance')}
        <p>Core records a receipt for the files the <a href="{OUTPUT}plan.site.txt">passing test</a> covered.</p>
        <h3>Pick it up on another machine.</h3>
        <p>Leave a checkpoint and push it with the code.</p>
        {command('writfold kb checkpoint --note "Batched at 500 and tested. Next: reflect, then close."')}
        <p>In the second clone, find the run and read where you stopped. You don’t rerun the tests.</p>
        {command('writfold kb runs --open')}
        {command('writfold kb resume')}
        <details class="sample" open>
          <summary>Batch ledger writes · second clone</summary>
          <pre>unit        <em class="st ok">satisfied</em>
reflected   <em class="st warn">open</em></pre>
          <p>The <a href="{OUTPUT}handover.site.txt">second clone</a> shows the test result, your last note and the one check left.</p>
        </details>
        <h3>Name the missing test.</h3>
        <p>The unit test counts transactions, not time. Write that down and propose a timing check for review.</p>
        {command('writfold kb checkpoint --note "reflection: replay timing is not checked."')}
        {command('writfold kb propose ticket HBR-131 --title "Check replay time in CI" --summary "Batching was chosen to keep replay under a minute; nothing checks that."')}
        {command('writfold kb gate run reflected')}
        <p><a href="{OUTPUT}reflect.site.txt">Both steps are done.</a> The one-minute goal is still untested, and the project now records that.</p>
        <p>More: the <a href="{OUTPUT.replace('/blob/', '/tree/')}">recorded demo</a>, the {guide('tour', 'tour')} and the {guide('README', 'guides')}.</p>''')}
  </main>
'''
page('quickstart.html', 'Get started — Writfold',
     'Install Writfold and its terminal agent with one command, start the agent, or follow a real change from decision to passing test to a second clone.',
     '/quickstart.html', quickstart)
