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
      <p class="lede">You changed one line after the tests passed. Does the old result still count? See what the <a href="/concepts.html">planned coding agent</a> would show you and what Core can verify today.</p>
    </section>
    {route(('unknown', 'Read', 'read'), ('policy', 'Policy', 'guard'), ('replay', 'Replay', 'resume'), ('receiver', 'Receive', 'share'), ('boundary', 'Proof', 'proof'))}
{chapter('unknown', 'Agent design preview', 'Did the agent get the whole line?', f'''<p>The fallback delay changed from 5 to 50 ms. A tool could read the right line and still lose the zero when building the next model request. The terminal alone can’t tell you.</p>
        <details class="sample" open>
          <summary>Illustration · a dropped byte</summary>
          <pre>Snapshot       fallback=5<b>0</b>
Tool result    fallback=5<b>0</b>
Next request   fallback=5</pre>
          <p>The request should stop here. Even if both digits made it through, you still wouldn’t know whether the model noticed the change.</p>
        </details>
        <p>For the <a href="{ISSUES}450">first agent milestone</a>, we plan to check the tool’s answer against the file you chose, then compare that answer with the actual request to the model.</p>''')}
{chapter('policy', 'Agent design preview', 'Who can run a test?', f'''<p>Give a reviewer permission to read a patch without letting it run commands. Writfold checks your project’s rules before acting, even when an agent starts a review. The reviewer can’t take more permissions than the agent that started it.</p>
        <details class="sample">
          <summary>Review a request · run the resolver tests</summary>
          <p><strong>Read-only reviewer:</strong> no shell. Asking for a test doesn’t grant permission to run it.</p>
          <p><strong>Patch author:</strong> if the test needs your approval, review the exact command and patch. Switch branches and the same approval won’t carry over.</p>
          <p><strong>Interrupted:</strong> if you quit before the test reports back, Writfold should tell you what it knows and wait rather than try again on its own.</p>
        </details>
        <p>These are <a href="{MAIN}docs/rfcs/2026-12-16-witnessed-turn.md">design requirements</a>, not results from a released agent.</p>''')}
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
{chapter('boundary', 'Core today / Assurance', 'Where proof ends.', f'''<p><strong>Proved in Lean.</strong> For the inputs supplied, specific <a href="{ASSURANCE}#proved">Rust decision functions</a> determine which step is current, whether a gate is met and whether a guard passes. Read the <a href="{LAWS}">laws</a>.</p>
        <p><strong>Model-checked.</strong> Bounded TLA+ models explore crashes and competing writers in the <a href="{MAIN}spec/KbWrite.tla">write protocol</a> and <a href="{MAIN}spec/RunGraph.tla">run graph</a>. These are <a href="{ASSURANCE}#model-checked">protocol checks</a>, not proofs of the filesystem.</p>
        <p><strong>Tested.</strong> <a href="{ASSURANCE}#tested">Reader and interruption tests</a> exercise how Core gets facts from files and recovers from interrupted writes.</p>
        <p><strong>Trusted.</strong> A name supplied with <code>--by</code> is not authentication. Neither a receipt nor a proof establishes that the model’s answer is correct. See the <a href="{ASSURANCE}#trusted-not-checked">trust assumptions</a> and <a href="{ASSURANCE}#claims-register">claims register</a>.</p>''')}
{chapter('preview', 'Release status', f'Core {VERSION}', f'''<p><a href="{REL}">Released {RELEASED}</a> for Linux x86_64 or WSL2. This pre-release includes the CLI and read-only watch view. Commands and formats may change. The coding agent is still a <a href="{ISSUES}449">design preview</a>.</p>
        <p><a href="/quickstart.html#install">Install Core →</a> · {guide('changes', 'Release notes')} · <a href="{DOCS}">Guides</a> · <a href="{MILESTONES}">Milestones</a> · <a href="{ISSUES}">Issues</a></p>''')}
  </main>
'''
page('assurance.html', 'Agent policy and Core evidence — Writfold',
     'See the proposed checks on native agent actions, replay a Core gate decision and learn which claims are proved, model-checked, tested or trusted.',
     '/assurance.html', assurance)
