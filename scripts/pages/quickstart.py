"""A real Core run in Harbor, distinct from the harness preview."""
from build_pages import DRY_RUN, ONE_LINER, REL, VERSION, chapter, copy_line, guide, page
from diagrams import route

EXAMPLES = 'https://github.com/writfold-dev/writfold-dev.github.io/blob/main/scripts/examples/'
OUTPUT = EXAMPLES + 'story/output/'


def command(text):
    return copy_line(text, text)


quickstart = f'''  <main id="main" class="wrap" tabindex="-1">
    <section class="hero" aria-labelledby="qs-title">
      <p class="eyebrow">Core CLI · Quickstart · <a href="{REL}">{VERSION}</a></p>
      <h1 id="qs-title">Two machines.<br><span>One run.</span></h1>
      <p class="lede">Start a fix, run the tests and pick it up in another clone with Core and Git. You can use Core today, on its own or with Claude Code. The <a href="/concepts.html">harness preview</a> is built on that same Core, and Core never needs it.</p>
    </section>
    {route(('install', 'Install', 'install'), ('recover', 'Find', 'read'), ('plan', 'Check', 'run'), ('handover', 'Share', 'share'), ('reflect', 'Reflect', 'note'))}
{chapter('install', '01 / Install', 'Get Writfold Core.', f'''<p>Linux x86_64 or WSL2. The <a href="/install.sh">installer</a> verifies the download and puts <code>writfold</code> in <code>~/.local/bin</code>. No agent, model or server required.</p>
        {copy_line(ONE_LINER, 'Install Writfold Core')}
        <details class="manual"><summary>Preview the install first</summary>
          {copy_line(DRY_RUN, 'Preview installation')}
          <p>Nothing is installed. See the {guide('install', 'install guide')} for manual setup and options.</p>
        </details>
        <details class="manual"><summary>Also install the web crawler</summary>
          {copy_line('curl -fsSL https://writfold.dev/install.sh | sh -s -- --with-crawl', 'Install Writfold Core and the crawler')}
          <p>Opt-in. Adds <code>writfold-crawl</code> next to <code>writfold</code>, checked by its own checksum first.</p>
        </details>
        <p>In your own Git repository, initialize the project knowledge base. This commits nothing.</p>
        {command('writfold kb init')}
        <details id="claude" class="sample" open>
          <summary>Using Claude Code?</summary>
          <p>The installer asks before adding the optional plugin. Its {guide('hooks', 'hooks')} bring the project brief, last checkpoint and unfinished checks into Claude Code when you start a session. When Claude shortens a long conversation, they restore your place in the plan. The hooks never call a model.</p>
        </details>''')}
{chapter('recover', '02 / Find', 'Why 500 rows?', f'''<p>From here we’re in <strong>Harbor</strong>, a small Rust service. These commands are highlights from a <a href="{EXAMPLES}story-demo.sh">runnable demo</a>, not a sequence for an empty repository. The script creates both clones and their history using Core, Git, Python 3 and Cargo.</p>
        <p>A reviewer wants to batch ledger writes. Find the decision and check its sources.</p>
        {command('writfold kb stale')}
        {command('writfold kb why "batch writes"')}
        <p>The decision sets a goal: replay in under a minute. The <a href="{OUTPUT}recover.site.txt">citation moved</a> when someone added a comment. The same lines now sit at 5–6 instead of 3–4.</p>''')}
{chapter('plan', '03 / Check', 'Change one line.', f'''<p>Start a run to track this fix. Give it Harbor’s <a href="{EXAMPLES}story/harbor/.writfold/plans/change.toml">change plan</a>. Its first step requires a check named <code>unit</code>.</p>
        {command('writfold kb checkpoint --new-run --project harbor --task "Batch ledger writes" --note "harbor-api writes the ledger itself, 500 rows a transaction."')}
        {command('writfold kb plan set change')}
        <p>In <code>src/ledger.rs</code>, change <code>BATCH</code> from 1 to 500. Run the project’s <a href="{EXAMPLES}story/harbor/.writfold/gates/unit.toml">unit gate</a>, then advance.</p>
        {command('writfold kb gate run unit')}
        {command('writfold kb plan advance')}
        <p>Core records a receipt for the covered files. The <a href="{OUTPUT}plan.site.txt">test passes</a>. But did it measure replay time?</p>''')}
{chapter('handover', '04 / Share', 'Switch machines.', f'''<p>Leave a checkpoint. Commit and push the run files with the code.</p>
        {command('writfold kb checkpoint --note "Batched at 500 and tested. Next: reflect, then close."')}
        <p>In the new clone, find the run by its task.</p>
        {command('writfold kb runs --open')}
        <p>Use its ID in <code>writfold kb resume RUN_ID --here</code> to make that run current. Now you can read it again by default:</p>
        {command('writfold kb resume')}
        <details class="sample" open>
          <summary>Batch ledger writes · second clone</summary>
          <pre>unit        satisfied
reflected   <b>open</b></pre>
          <p>The <a href="{OUTPUT}handover.site.txt">second clone</a> shows the original test result, the last note and the one check left. You don’t have to rerun the tests to find out what happened.</p>
        </details>''')}
{chapter('reflect', '05 / Reflect', 'Name the missing test.', f'''<p>The unit test checks the number of transactions, not the clock. Propose a timing check for review.</p>
        {command('writfold kb checkpoint --note "reflection: replay timing is not checked."')}
        {command('writfold kb propose ticket HBR-131 --title "Check replay time in CI" --summary "Batching was chosen to keep replay under a minute; nothing checks that."')}
        <p>Harbor’s last gate checks for a reflection and a proposal or a reason to skip one. The proposal stays local until you accept it.</p>
        {command('writfold kb gate run reflected')}
        {command('writfold kb plan advance')}
        <p><a href="{OUTPUT}reflect.site.txt">Both steps are complete.</a> The one-minute goal is still untested.</p>''')}
{chapter('next', 'Keep exploring', 'Follow the evidence.', f'''<p>Read the <a href="{OUTPUT.replace('/blob/', '/tree/')}">recorded demo</a> and the {guide('tour', 'Core tour')}, or browse the {guide('README', 'guides')}. See <a href="/assurance.html">how Core decides what passes →</a></p>''')}
  </main>
'''
page('quickstart.html', 'Writfold Core CLI — Install and quickstart',
     'Install the standalone Core CLI and optional Claude Code hooks. Follow a recorded Rust change from project decision to unit test to a second clone.',
     '/quickstart.html', quickstart)
