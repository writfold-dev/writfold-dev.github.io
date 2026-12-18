"""The resolver incident from the terminal, from first read to a clean clone."""
from build_pages import ISSUES, chapter, copy_line, guide, page
from diagrams import route

concepts = f'''  <main id="main" class="wrap" tabindex="-1">
    <section class="hero" aria-labelledby="concepts-title">
      <p class="eyebrow">Harness tour · Preview</p>
      <h1 id="concepts-title">One default.<br><span>Two refusals.</span></h1>
      <p class="lede">Follow the scripted demo as an agent restores a 5 ms default. It is mock output from a pull request: a scripted model, canned tools and a table standing in for your rules. Core, the CLI, is the part you can install today.</p>
    </section>
    {route(('knowledge', 'Read', 'read'), ('execution', 'Edit', 'edit'), ('branches', 'Review', 'branch'), ('evidence', 'Stop', 'run'), ('continuity', 'Resume', 'resume'))}
{chapter('knowledge', '01 / Read', 'What did it actually see?', '''<p>The agent opens the config loader. The tool answers with the lines and a trailer in Core’s receipt language.</p>
        <details class="sample" open>
          <summary>Read(src/config.rs)</summary>
          <pre># coverage=partial left=178 source=src/config.rs@4f2a91c#L90-L95 record=ledger:read</pre>
          <p>Partial means the agent saw six lines and 178 are unread. In the design, the record is written before the model sees the answer, and a read that can’t say what it covered is <code>unknown</code>, never a pass.</p>
        </details>
        <p>The harness has six tools: <code>read</code>, <code>search</code>, <code>edit</code>, <code>run</code>, <code>kb</code> and <code>skill</code>. <code>kb</code> is the Core verb you already know, run inside the session.</p>''')}
{chapter('execution', '02 / Edit', 'Read the guideline first.', '''<p>The agent tries to edit. Your project’s rule says an edit to a Rust file owes a whole read of <code>docs/rust.md</code>. The edit is refused before it runs.</p>
        <details class="sample" open>
          <summary>refused at pre-tool</summary>
          <pre>✗ refused at pre-tool: rule guidelines-first: an edit to **/*.rs owes a whole read of docs/rust.md since the last cut
  next: read docs/rust.md</pre>
          <p>A pass prints nothing. A refusal prints the rule, what it owes and one line to run. The agent reads the file and the edit goes through.</p>
        </details>
        <p>In the design, the policy is asked at seventeen sites, from session start to session end. The list is closed, and a site that doesn’t answer in time counts as a refusal. Where the harness can do the missing step itself, such as loading a skill, it will, and the agent retries with it in hand. That second part is planned.</p>''')}
{chapter('branches', '03 / Review', 'Ask another agent.', '''<p>The agent spawns a reviewer. In the demo the spawn is scripted and its receipt says <code>coverage=unknown</code>: the harness knows it asked, not what the reviewer saw.</p>
        <details class="sample" open>
          <summary>Spawn(reviewer)</summary>
          <pre># coverage=unknown source=none record=ledger:spawn reviewer</pre>
          <p>Real subagents, mail between sessions on a machine, session trees and loops are planned. The terminal preview shows them as illustrations.</p>
        </details>''')}
{chapter('evidence', '04 / Stop', 'Done needs a result.', '''<p>The agent says it’s done. Your plan’s current step owes a gate called <strong>unit</strong>, so the turn can’t end settled.</p>
        <details class="sample" open>
          <summary>refused at stop</summary>
          <pre>✗ refused at stop: rule finish-with-gates: step fix owes gate unit [open]
  next: kb gate run unit</pre>
          <p>The agent runs the gate through <code>kb</code>. Core records which files it covered. Then the turn ends. If you edit a covered file afterwards, the result is stale. <a href="/assurance.html">See what counts →</a></p>
        </details>
        <details class="sample">
          <summary>What about Code Mode?</summary>
          <p>Letting an agent write a script that calls its tools is an idea we’ve <a href="https://github.com/writfold-dev/writfold/issues/459">set aside for now</a>. Nothing in the harness depends on it.</p>
        </details>''')}
{chapter('continuity', '05 / Resume', 'Close the laptop.', '''<p>Core already keeps the checkpoint, the plan and the unfinished gates in Git, so the next session starts from them. You can do this today with the CLI, with or without Claude Code. In the harness, session search and automatic reloading are planned.</p>
        <details class="sample" open>
          <summary>Checkpoint draft · config default</summary>
          <pre><b>Keep</b>     Default fallback is 5 ms.
<b>Open</b>     Reviewer feedback.
<b>Next</b>     Run unit again after any edit.</pre>
          <p>Share the note with the patch. Your conversation stays local.</p>
        </details>''')}
{chapter('improvement', 'Available now / Core CLI', 'Use Core today.', f'''<p>You can use Core on its own today. Follow a shared run in the read-only {guide('watch', 'watch view')}, without running an agent.</p>
        {copy_line('writfold watch', 'Watch recorded work')}
        <p>Propose follow-up work and decide whether to keep it. See {guide('feeding-back', 'proposals')}, {guide('skills', 'skills')} and {guide('ontology-ladder', 'project vocabulary')} in the guides.</p>
        <p><a href="/quickstart.html">Try a real handover with Core →</a> · <a href="{ISSUES}450">Harness roadmap</a></p>''')}
  </main>
'''
page('concepts.html', 'Harness tour — Writfold',
     'Follow the scripted harness demo: receipts on a read, a refusal before an edit, a refusal at stop. Core, the CLI, carries the run today.',
     '/concepts.html', concepts)
