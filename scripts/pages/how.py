"""How it works: rules in files, a refusal that says what to do, results that go stale, and what is proved."""
from build_pages import GUIDE, chapter, guide, page
from diagrams import route

MAIN = 'https://github.com/writfold-dev/writfold/blob/main/'
ASSURANCE = GUIDE + 'assurance.md'
LAWS = MAIN + 'docs/writfold/laws.md'

how = f'''  <main id="main" class="wrap" tabindex="-1">
    <section class="hero" aria-labelledby="how-title">
      <p class="eyebrow">How it works</p>
      <h1 id="how-title">“Tests passed.”<br><span>On which patch?</span></h1>
      <p class="lede">You changed one line after the tests passed. Does the old result still count? Writfold keeps the answer in Git, where you and your agent can both check it.</p>
    </section>
    {route(('rules', 'Rules', 'guard'), ('refusal', 'Refusal', 'run'), ('receipts', 'Receipts', 'resume'), ('proof', 'Proof', 'proof'))}
{chapter('rules', '01 / Rules', 'Your project writes them down.', f'''<p>A <strong>plan</strong> lists the steps of a change. A <strong>gate</strong> is a check a step needs, such as “the unit tests pass”. A <strong>rule</strong> says what must be true before the agent may do something, such as “read the style guide before editing Rust”.</p>
        <p>All of it is plain files under <code>.writfold/</code>, committed with your code. The CLI, the Claude Code hooks and the terminal agent read the same files, so they agree.</p>''')}
{chapter('refusal', '02 / Refusal', 'A no that tells you what to do.', f'''<p>In the terminal agent, every call is checked before it runs. A pass prints nothing. A refusal prints the rule, what it wants and one line to run. If a check can’t answer, that counts as a no.</p>
        <details class="sample" open>
          <summary>The agent says it’s done</summary>
          <pre>✗ refused at stop: rule finish-with-gates: step fix owes gate unit [open]
  next: kb gate run unit</pre>
          <p>The agent runs the gate, Core records which files it covered, and then the turn can end.</p>
        </details>
        <p>Every tool answer also ends with a line saying how much it covered, such as “read six lines, 178 unread”, so the agent and you both know what it actually saw.</p>''')}
{chapter('receipts', '03 / Receipts', 'What still counts?', f'''<p>When you run a gate through Core, the {guide('gates', 'receipt')} records which files it covered and which version of the check ran. A test run by hand leaves no such record.</p>
        <details class="sample" open>
          <summary>Change one input</summary>
          <pre>Original clone        design satisfied
Edit src/app.txt      design <b>stale</b>
Damage the receipt    design <b>open</b> · invalid record</pre>
          <p>Edit a covered file and the result goes stale. Damage the receipt and Core has no valid result to rely on. Either way, the earlier history stays. {guide('execution-replay', 'Try it yourself')}.</p>
        </details>
        <p>If Core can’t read a file it needs, the answer is <a href="{LAWS}#calculusunknown_never_passes">unknown</a>, never a pass.</p>
        <p>You can also check a push at the other end. A {guide('receiver', 'pre-receive hook')} judges it by the protected branch’s policy, so a patch can’t pick its own rules.</p>''')}
{chapter('proof', '04 / Proof', 'What is checked, and how.', f'''<p><strong>Proved in Lean.</strong> The <a href="{ASSURANCE}#proved">decision functions</a> that pick the current step, say whether a gate is met and whether a guard passes. See the <a href="{LAWS}">laws</a>.</p>
        <p><strong>Model-checked.</strong> Bounded TLA+ models explore crashes and competing writers in the <a href="{MAIN}spec/KbWrite.tla">write protocol</a> and <a href="{MAIN}spec/RunGraph.tla">run graph</a>.</p>
        <p><strong>Tested.</strong> <a href="{ASSURANCE}#tested">Reader and interruption tests</a> cover how Core gets facts from files and recovers from interrupted writes.</p>
        <p><strong>Trusted.</strong> A name given with <code>--by</code> is not authentication, and a receipt doesn’t show the model’s answer is right. The {guide('assurance', 'assurance page')} lists what is assumed.</p>''')}
  </main>
'''
page('how-it-works.html', 'How it works — Writfold',
     'Rules in files, refusals that say what to do, receipts that go stale when the code changes, and what is proved, model-checked and tested.',
     '/how-it-works.html', how)
