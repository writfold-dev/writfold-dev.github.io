"""A short tour of Harbor. The complete run and its output stay in the repository."""
from build_pages import DRY_RUN, ONE_LINER, copy_line, guide, page

EXAMPLES = 'https://github.com/writfold-dev/writfold-dev.github.io/blob/main/scripts/examples/'


def beat(sid, n, title, body):
    return f'''
    <section id="{sid}" class="section beat" aria-labelledby="{sid}-title">
      <div class="section-heading"><p class="eyebrow">{n} of 5</p><h2 id="{sid}-title">{title}</h2></div>
      <div>
{body}
      </div>
    </section>
'''


def command(text):
    return copy_line(text, ' '.join(text.split()[:4]))


quickstart = f'''  <main id="main" class="wrap" tabindex="-1">
    <section class="hero" aria-labelledby="qs-title">
      <p class="eyebrow">Quickstart</p>
      <h1 id="qs-title">One repository.<br><span>One run, five steps.</span></h1>
      <p class="lede">Follow a change to Harbor, a small Rust service. The <a href="{EXAMPLES}story-demo.sh">demo script</a> sets up the example files and runs the full story. These are the key commands.</p>
    </section>
{beat('install', 1, 'Install and start', f'''      <p>Install the Linux x86_64 binary on Linux or WSL2. The installer checks the download and asks before adding the Claude Code plugin.</p>
      {copy_line(ONE_LINER, 'Install command')}
      <details class="manual"><summary>Preview the install</summary>
        {copy_line(DRY_RUN, 'Preview installation')}
        <p>See the {guide('install', 'install guide')} for manual setup and options.</p>
      </details>
      <p>In your Git repository, create a knowledge base. This commits nothing.</p>
      {command('writfold kb init')}''')}
{beat('recover', 2, 'Find the reason', f'''      <p>Why does Harbor batch ledger writes? Read the decision, then check whether its sources have moved.</p>
      {command('writfold kb stale')}
      {command('writfold kb why "batch writes"')}''')}
{beat('plan', 3, 'Track the work', f'''      <p>Start a run and attach Harbor&rsquo;s <a href="{EXAMPLES}story/harbor/.writfold/plans/change.toml">change plan</a>.</p>
      {command('writfold kb checkpoint --new-run --project harbor --task "Batch ledger writes" --note "Use batches of 500."')}
      {command('writfold kb plan set change')}
      <p>After editing the code, run the unit tests. The step advances only when its required checks pass.</p>
      {command('writfold kb gate run unit')}
      {command('writfold kb plan advance')}''')}
{beat('handover', 4, 'Hand it over', f'''      <p>Leave a note. Commit and push the run files with your change.</p>
      {command('writfold kb checkpoint --note "Batched at 500 and tested. Next: reflect, then close."')}
      <p>In a fresh clone, read the plan, outstanding checks and last note.</p>
      {command('writfold kb resume')}
      <p class="fine-print">To continue writing in that run, use <code>writfold kb resume RUN_ID --here</code> with the ID shown.</p>''')}
{beat('reflect', 5, 'Record a lesson', f'''      <p>Harbor asks for a reflection and either a proposal or a reason to skip one. A person decides which proposals to keep.</p>
      {command('writfold kb checkpoint --note "reflection: replay timing is not checked."')}
      {command('writfold kb propose ticket HBR-131 --title "Check replay time" --summary "Test the one-minute target."')}
      <p>Check that the reflection was recorded, then finish the plan.</p>
      {command('writfold kb gate run reflected')}
      {command('writfold kb plan advance')}''')}
    <section id="next" class="section" aria-labelledby="next-title">
      <div class="section-heading"><h2 id="next-title">Go further</h2></div>
      <p>See the <a href="{EXAMPLES}story/output/">demo transcripts</a>, take the {guide('tour', 'tour')} or browse the {guide('README', 'guides')}.</p>
    </section>
  </main>
'''
page('quickstart.html', 'Quickstart — Writfold',
     'Follow a change through Harbor: find a decision, track a plan, check the work and hand it over.',
     '/quickstart.html', quickstart)
