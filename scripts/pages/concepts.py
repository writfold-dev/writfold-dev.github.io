"""The resolver incident from the terminal, from first read to a clean clone."""
from build_pages import ISSUES, chapter, copy_line, guide, page
from diagrams import route

concepts = f'''  <main id="main" class="wrap" tabindex="-1">
    <section class="hero" aria-labelledby="concepts-title">
      <p class="eyebrow">Agent tour · Design preview</p>
      <h1 id="concepts-title">One bug.<br><span>Two ways out.</span></h1>
      <p class="lede">A package depends on itself. Your build hangs. Follow the bug from the <a href="/#terminal">interactive preview</a> as you compare two fixes, ask for a review and pick up the work the next day.</p>
    </section>
    {route(('knowledge', 'Read', 'read'), ('execution', 'Edit', 'edit'), ('branches', 'Branch', 'branch'), ('evidence', 'Run', 'run'), ('continuity', 'Resume', 'resume'))}
{chapter('knowledge', '01 / Read', 'Why does it hang?', '''<p>Choose the project and confirm the run, the record of this fix. Writfold brings back yesterday’s note: the build only hangs when a dependency leads back to a package you’ve already visited.</p>
        <details class="sample" open>
          <summary>❯ Find the cycle in the resolver.</summary>
          <pre>graph.rs · lines 92–95 of 184

fn visit(&amp;mut self, node: NodeId) {
    self.visit_deps(node);
    <b>self.visited.insert(node);</b>
}</pre>
          <p>The node gets marked on the way out. A package that points back to itself never gets that far.</p>
        </details>
        <p>Start with <code>read</code>. Search for callers, open a few lines or look up an earlier decision without giving the agent a shell. If a result gets cut short, see where it stopped and ask for the next page.</p>
        <p>Every session uses Writfold Core. That’s where the agent finds the project’s knowledge base, skills and last checkpoint. Core also applies your project’s rules and tracks the checks each step needs.</p>''')}
{chapter('execution', '02 / Edit', 'Mark it on the way in.', '''<p>Ask the agent to skip nodes it’s already seen. The <code>edit</code> tool replaces only text the agent read, and only if it matches once in the file. If a change needs your approval, review the exact diff first.</p>
        <details class="sample" open>
          <summary>edit · graph.rs · patch A</summary>
          <pre><ins>+ if self.visited.contains(&amp;node) {
+     return;
+ }
+ self.visited.insert(node);</ins>
  self.visit_deps(node);
<del>− self.visited.insert(node);</del></pre>
          <p>Try the change in a private copy. Your checkout stays untouched. Export the patch for review when you’re ready.</p>
        </details>
        <details class="sample">
          <summary>What if you save the file while reviewing?</summary>
          <p>Even a change above the highlighted lines invalidates the old approval. Writfold asks for a fresh read so you can compare against the new version.</p>
        </details>''')}
{chapter('branches', '03 / Branch &amp; review', 'Keep both ideas open.', '''<p>What happens with a chain ten thousand packages deep? Leave the small fix with a reviewer. Open <code>/tree</code>, preview the failing case and submit a new prompt there to try a walk without recursion.</p>
        <details class="sample" open>
          <summary>A · Keep the recursive walk</summary>
          <pre><b>scout → tester@fixtures</b>
Does the suite cover a package pointing to itself?

<b>tester@fixtures → scout</b>
Only two-node cycles. I’ll add a self-loop fixture.</pre>
          <p>Pair two sessions on your machine to ask the test agent directly. A queued question is still waiting in the inbox. You can watch the reviewer work without redirecting the answer.</p>
        </details>
        <details class="sample">
          <summary>B · Try an explicit stack</summary>
          <pre><b>❯ Try an iterative walk. Keep dependency order.</b></pre>
          <p>Start from the earlier files in a separate workspace. Choose what the new branch can do and how much of the remaining budget it can spend. The reviewer and its messages stay on A.</p>
        </details>
        <p>Keep typing while the agents work. Collapse routine reads, expand a diff and choose which rows and meters to keep below the prompt. Failures, questions and approval requests stay visible.</p>''')}
{chapter('evidence', '04 / Run', 'Give it five tries.', '''<p>Try the smaller patch first. Use <code>run</code> to test it in isolation. Want the agent to keep working until the test passes? Set a limit and review the command and permissions before it starts.</p>
        <details class="sample" open>
          <summary>/loop 5 --until 'cargo test -p resolver'</summary>
          <pre>1   Reproduce the cycle       2 failed
2   Track visited packages    1 failed
3   Check the root first      exit 0

<b>Stopped · 2 attempts unused</b></pre>
          <p>If the same test fails and the agent has no new idea, it pauses early. Running out of tries leaves the work incomplete.</p>
        </details>
        <details class="sample">
          <summary>What about Code Mode?</summary>
          <p>The preview shows an idea we’ve <a href="https://github.com/writfold-dev/writfold/issues/459">set aside for now</a>: let a script call the agent’s tools to share a shortlist of failures. First we want to see how far a regular test command and a few targeted reads can take us.</p>
        </details>
        <p>The test passed. Your project also requires a check called <strong>unit</strong>. Run that check on the patch so Core can record exactly what passed. If you edit a file it covered, the old result no longer counts. <a href="/assurance.html">See what counts →</a></p>''')}
{chapter('continuity', '05 / Resume', 'Close the laptop.', '''<p>Tomorrow, type <code>/resume</code> and search your saved sessions for “resolver”. Writfold compares the files with the versions you left behind. If you quit mid-test, it looks for that result. If it can’t tell what happened, it stops for you to investigate.</p>
        <details class="sample" open>
          <summary>Checkpoint draft · resolver fix</summary>
          <pre><b>Keep</b>     Mark each node before following its dependencies.
<b>Why</b>      Break the cycle with the smaller patch.
<b>Open</b>     Review the new self-loop test.
<b>Next</b>     Run unit again after applying the patch.</pre>
          <p>Share the note with the patch. Your conversation and approvals stay local.</p>
        </details>
        <p>When a conversation gets too long, Writfold reloads the checkpoint, plan and unfinished checks from Core. If a required piece won’t fit, the agent pauses. Switching machines? Commit and push the parts you want to take with you.</p>''')}
{chapter('improvement', 'Available now / Core CLI', 'Leave a test for next time.', f'''<p>You can use Core on its own today. Follow a shared run in the read-only {guide('watch', 'watch view')}, without running an agent.</p>
        {copy_line('writfold watch', 'Watch recorded work')}
        <p>Propose a ticket for the deep dependency test. You decide whether to keep it. See {guide('feeding-back', 'proposals')}, {guide('skills', 'skills')} and {guide('ontology-ladder', 'project vocabulary')} in the guides.</p>
        <p><a href="/quickstart.html">Try a real handover with Core →</a> · <a href="{ISSUES}450">Agent roadmap</a></p>''')}
  </main>
'''
page('concepts.html', 'Agent tour — Writfold',
     'Design preview: trace a resolver bug, branch a session, ask another agent for review and check the patch. Core carries the run into the next session.',
     '/concepts.html', concepts)
