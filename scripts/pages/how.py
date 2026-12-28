"""How it works: rules in files, a refusal that says what to do, results that go stale, and what is proved."""
from build_pages import GUIDE, SITE, chapter, guide, page
from diagrams import route
from term import rows

MAIN = 'https://github.com/writfold-dev/writfold/blob/main/'
ASSURANCE = GUIDE + 'assurance.md'
LAWS = MAIN + 'docs/writfold/laws.md'
TAUTEN = MAIN + 'docs/writfold/tauten-adoption.md'
REFUSAL = (SITE / 'scripts/pages/refusal.ansi').read_text(encoding='utf-8')

how = f'''  <main id="main" class="wrap" tabindex="-1">
    <section class="hero" aria-labelledby="how-title">
      <h1 id="how-title">“Tests passed.”<br><span>On which patch?</span></h1>
      <p class="lede">You changed one line after the tests passed. Does the old result still count? Writfold keeps the answer in Git, where you and your agent can both check it.</p>
    </section>
    {route(('rules', 'Rules', 'guard'), ('refusal', 'Refusal', 'run'), ('receipts', 'Receipts', 'resume'), ('proof', 'Proof', 'proof'))}
{chapter('rules', 'Rules', 'Your project writes them down.', f'''<p>A <strong>plan</strong> lists the steps of a change. A <strong>gate</strong> is a check a step needs, such as “the unit tests pass”. A <strong>rule</strong> says what must be true before the agent may do something, such as “read the style guide before editing Rust”.</p>
        <p>All of it is plain files under <code>.writfold/</code>, committed with your code. The CLI, the Claude Code hooks and the terminal agent read the same files, so they agree.</p>''')}
{chapter('refusal', 'Refusal', 'A refusal that says what to do.', f'''<p>In the terminal agent, every call is checked before it runs. A pass prints nothing. A refusal prints the rule, what it wants and one line to run. If a check can’t answer, that counts as a no.</p>
        <figure class="shot inline-shot">
          <div class="window compact">
            <div class="bar"><span class="lights" aria-hidden="true"><i></i><i></i><i></i></span><span>writfold-agent --demo · pre-tool &amp; stop guards</span></div>
            <pre class="t" tabindex="0" role="region" aria-label="The agent tries to edit src/config.rs, is refused by guidelines-first until it reads docs/rust.md, applies the diff, and is refused at stop until kb gate run unit passes.">{rows(REFUSAL)}</pre>
          </div>
          <figcaption>A pre-tool rule blocks an edit until the guide is read; a stop rule blocks finishing until the unit gate runs.</figcaption>
        </figure>
        <p>Every tool answer also ends with a line saying how much it covered, such as “partial · L90-L95 · 178 lines left”, so you and the agent both know what it saw.</p>''')}
{chapter('receipts', 'Receipts', 'What still counts?', f'''<p>When you run a gate through Core, the {guide('gates', 'receipt')} records which files it covered and which version of the check ran. A test run by hand leaves no such record.</p>
        <details class="sample" open>
          <summary>Change one input</summary>
          <pre>Original clone        design  <em class="st ok">satisfied</em>
Edit src/app.txt      design  <em class="st warn">stale</em>
Damage the receipt    design  <em class="st err">open · invalid record</em></pre>
          <p>Edit a covered file and the result goes stale. Damage the receipt and Core has no valid result to rely on. Either way, the earlier history stays. {guide('execution-replay', 'Try it yourself')}.</p>
        </details>
        <p>If Core can’t read a file it needs, the answer is <a href="{LAWS}#calculusunknown_never_passes">unknown</a>, never a pass.</p>
        <p>You can also check a push at the other end. A {guide('receiver', 'pre-receive hook')} judges it by the protected branch’s policy, so a patch can’t pick its own rules.</p>''')}
{chapter('proof', 'Proof', 'How it’s checked.', f'''<p><strong>Proved in Lean.</strong> The <a href="{ASSURANCE}#proved">decision functions</a> in <code>writfold-core</code> are extracted with Charon and Aeneas and proved in Lean 4 (673 calibrated claims, 7,397 theorems), with pure domain types emitted to Lean. See the <a href="{LAWS}">laws</a>.</p>
        <p><strong>Checked at compile time.</strong> <a href="{TAUTEN}">tauten 2.0</a> enforces zero-effect pure crates, narrow startup capabilities (origin-pinned HTTP redirect policies, clocks and directories), linear atomic-publish handles, zero detached thread handles and a transitive persisted-record lock.</p>
        <p><strong>Model-checked.</strong> 351 bounded TLA+, Kani and loom runs explore crashes, competing writers and concurrency races in the <a href="{MAIN}spec/KbWrite.tla">write protocol</a> and <a href="{MAIN}spec/RunGraph.tla">run graph</a>.</p>
        <p><strong>Tested and trusted.</strong> <a href="{ASSURANCE}#tested">Reader and interruption tests</a> cover IO and recovery; a name given with <code>--by</code> is not authentication, and a receipt doesn’t prove the model’s answer is right. The {guide('assurance', 'assurance page')} lists what is assumed.</p>''')}
  </main>
'''
page('how-it-works.html', 'How it works — Writfold',
     'Rules in files, refusals that say what to do, receipts that go stale when the code changes, and what is proved, checked at compile time, model-checked and tested.',
     '/how-it-works.html', how)
