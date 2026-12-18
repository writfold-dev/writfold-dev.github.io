"""Separate proposed native checks from the evidence for Core."""
from build_pages import DOCS, GUIDE, ISSUES, MILESTONES, RELEASED, REL, VERSION, chapter, guide, page
from diagrams import route

MAIN = 'https://github.com/writfold-dev/writfold/blob/main/'
ASSURANCE = GUIDE + 'assurance.md'
LAWS = MAIN + 'docs/writfold/laws.md'

assurance = f'''  <main id="main" class="wrap" tabindex="-1">
    <section class="hero" aria-labelledby="assurance-title">
      <p class="eyebrow">Assurance</p>
      <h1 id="assurance-title">“Tests passed.”<br><span>On which patch?</span></h1>
      <p class="lede">You changed one line after the tests passed. Does the old result still count? See what the <a href="/concepts.html">harness preview</a> shows and what Core can verify today.</p>
    </section>
    {route(('unknown', 'Read', 'read'), ('policy', 'Policy', 'guard'), ('replay', 'Replay', 'resume'), ('receiver', 'Receive', 'share'), ('boundary', 'Proof', 'proof'))}
{chapter('unknown', 'Harness preview', 'Did the agent get the whole line?', f'''<p>The fallback delay is 50 ms and should be 5. A tool could read the right line and still lose the zero on its way to the model. The terminal alone can’t tell you.</p>
        <details class="sample" open>
          <summary>Mock output · a partial read</summary>
          <pre># coverage=partial left=178 source=src/config.rs@4f2a91c#L90-L95 record=ledger:read</pre>
          <p>In the scripted demo, each tool result ends with a trailer: how much it covered, what was left, the file and revision, and the record. That output is canned. It shows the shape, not a measurement.</p>
        </details>
        <p>Planned: compare the tool’s answer with the actual request to the model, for the <a href="{ISSUES}450">first agent milestone</a>.</p>''')}
{chapter('policy', 'Harness preview', 'Who can say no?', f'''<p>The design asks Writfold’s policy at seventeen sites, from session start to session end, before an effect runs. The list is closed. A site that doesn’t answer in time counts as a refusal, never a pass. Your rules, plans and delivery modes are the same files Core reads.</p>
        <details class="sample" open>
          <summary>Mock output · a refusal</summary>
          <pre>✗ refused at stop: rule finish-with-gates: step fix owes gate unit [open]
  next: kb gate run unit</pre>
          <p>A pass prints nothing. A refusal names the rule and one command. In the demo a table stands in for the policy, not a real project’s rules.</p>
        </details>
        <p>Real policy at the sites, delivery checks such as prose lints, and a reviewer that can’t take more permissions than the agent that started it are planned. See the <a href="{MAIN}docs/rfcs/2026-12-18-harness-machinery.md">machinery RFC</a> and <a href="{MAIN}docs/rfcs/2026-12-16-witnessed-turn.md">design requirements</a>.</p>''')}
{chapter('replay', 'Core today / Evidence', 'What still counts?', f'''<p>A <strong>gate</strong> is a check your project requires. When you run it through Core, the <a href="{GUIDE}gates.md">receipt</a> records which code it covered and which version of the check ran. A test you ran by hand doesn’t create that record. Neither does a waiver.</p>
        <details class="sample" open>
          <summary>Core replay · change one input</summary>
          <pre>Original clone        design satisfied
Edit src/app.txt      design <b>stale</b>
Damage the receipt    design <b>open</b> · invalid record</pre>
          <p>Start from the original each time. Edit a covered file and the result goes stale. Damage the receipt instead and Core has no valid result to rely on. Neither change erases the history of the earlier step.</p>
        </details>
        <p>{guide('execution-replay', 'Reproduce the two-clone comparison')}. If Core can’t read a required file, the answer is <a href="{LAWS}#calculusunknown_never_passes">unknown</a>, never a pass. Reporting <a href="{LAWS}#calculusnone_needs_whole">none</a> requires looking through the entire relevant set.</p>''')}
{chapter('receiver', 'Core today / Policy', 'Who judges a push?', f'''<p>{guide('hooks', 'Claude Code hooks')} can ask or refuse before a tool call the host reports. A missed event or a timeout can still leave a call unguarded.</p>
        <p>At the receiving end, an installed <a href="{GUIDE}receiver.md">pre-receive hook</a> can check the proposed commit using the protected branch’s policy and its own evidence. The patch can’t choose its own rules. You still need to protect the runner and isolate untrusted code.</p>''')}
{chapter('boundary', 'Core today / Assurance', 'Where proof ends.', f'''<p><strong>Proved in Lean, on a branch.</strong> The turn kernel, the rule for what a harness turn may do next, has Lean proofs over the Rust: nothing dispatches without a pass, nothing unrecorded reaches the model, and a turn can’t end settled without the stop check. They are on an <a href="https://github.com/writfold-dev/writfold/pull/485">open pull request</a>, not in a release, and the harness that would use them is a mock.</p>
        <p><strong>Proved in Lean, released.</strong> For the inputs supplied, specific <a href="{ASSURANCE}#proved">Rust decision functions</a> determine which step is current, whether a gate is met and whether a guard passes. Read the <a href="{LAWS}">laws</a>.</p>
        <p><strong>Model-checked.</strong> Bounded TLA+ models explore crashes and competing writers in the <a href="{MAIN}spec/KbWrite.tla">write protocol</a> and <a href="{MAIN}spec/RunGraph.tla">run graph</a>. These are <a href="{ASSURANCE}#model-checked">protocol checks</a>, not proofs of the filesystem.</p>
        <p><strong>Tested.</strong> <a href="{ASSURANCE}#tested">Reader and interruption tests</a> exercise how Core gets facts from files and recovers from interrupted writes.</p>
        <p><strong>Trusted.</strong> A name supplied with <code>--by</code> is not authentication. Neither a receipt nor a proof establishes that the model’s answer is correct. See the <a href="{ASSURANCE}#trusted-not-checked">trust assumptions</a> and <a href="{ASSURANCE}#claims-register">claims register</a>.</p>''')}
{chapter('preview', 'Release status', f'Core {VERSION}', f'''<p><a href="{REL}">Released {RELEASED}</a> for Linux x86_64 or WSL2. This pre-release includes the CLI and read-only watch view. Commands and formats may change. The harness is a <a href="{ISSUES}449">preview</a> that plays scripted output. It has no release.</p>
        <p><a href="/quickstart.html#install">Install Core →</a> · {guide('changes', 'Release notes')} · <a href="{DOCS}">Guides</a> · <a href="{MILESTONES}">Milestones</a> · <a href="{ISSUES}">Issues</a></p>''')}
  </main>
'''
page('assurance.html', 'Agent policy and Core evidence — Writfold',
     'See the proposed checks on native agent actions, replay a Core gate decision and learn which claims are proved, model-checked, tested or trusted.',
     '/assurance.html', assurance)
