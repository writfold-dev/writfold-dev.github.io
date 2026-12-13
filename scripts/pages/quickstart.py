"""The quickstart: one repository, one run, five beats. Built by scripts/build_pages.py, which imports this module."""
from build_pages import *  # noqa: F401,F403  the shared parts: page, pre, shot, file_panel, guide …

# One repository, harbor, and one run, "Batch ledger writes", in five beats. Every panel
# is cut with shot() from scripts/examples/story/output/<beat>.site.txt, which
# scripts/examples/story-demo.sh writes with the release binary (README, "Writing pages").

def beat(sid, n, title, body):
    return f'''
    <section id="{sid}" class="section beat" aria-labelledby="{sid}-title">
      <div class="section-heading"><p class="eyebrow">{n} of 5</p><h2 id="{sid}-title">{title}</h2></div>
      <div>
{body}
      </div>
    </section>
'''

def panel(caption, *texts):
    return f'      <p>{caption}</p>\n      {pre("Command and its output", chr(10).join(texts))}'

QS = lambda page, cmd, **kw: shot(page, cmd, **kw)
quickstart = f'''  <main id="main" class="wrap" tabindex="-1">
    <section class="hero" aria-labelledby="qs-title">
      <p class="eyebrow">Quickstart</p>
      <h1 id="qs-title">One repository.<br><span>One run, five steps.</span></h1>
      <p class="lede">A small Rust service, <code>harbor</code>, and one task: <em>Batch ledger writes</em>. You install Writfold, recover what the project already knows, plan and check the change, hand it to another machine, and close it with a reflection. Every panel is real output of <code>writfold {CAPTURED}</code>, trimmed: <code>…</code> stands for a run ID, a digest, a path or lines left out.</p>
    </section>
{beat("install", 1, "Install and start", f"""      <p>One static binary for Linux x86_64 or WSL2. The installer prints its plan first, with every path it will touch, and asks before it adds the Claude Code plugin.</p>
      {copy_line(ONE_LINER, "Install command")}
      {panel("To see the plan without installing, add <code>-s -- --dry-run</code>. Here the same script runs from a saved copy:",
             QS("install", "--dry-run", keep=[r"^  (version|platform|verify|install|plugin|untouched) ", r"^Dry run"]))}
      <details class="manual"><summary>What the installer does, and doing it by hand</summary>
        <ul class="steps">
          <li>downloads <code>writfold-x86_64-linux-musl</code> and its <code>.sha256</code> from the GitHub release into a temporary directory;</li>
          <li>checks the SHA-256 against the release and against the checksum pinned in the script, before installing anything;</li>
          <li>writes one file, <code>~/.local/bin/writfold</code>, without sudo and without editing your shell startup files;</li>
          <li>asks before running the <code>claude</code> CLI to add the plugin; with no terminal to ask on, it prints the two commands instead.</li>
        </ul>
        <p class="fine-print">Options: <code>--no-plugin</code>, <code>--plugin</code>, <code>--yes</code>, <code>--prefix DIR</code>, <code>--version V</code>. <a href="/install.sh">Read the script</a>, or install by hand:</p>
        {pre("Manual download and install commands", MANUAL, "shell")}
        <p class="fine-print">The full version is the {guide("install", "install guide")}.</p>
      </details>
      {panel("In the repository, <code>kb init</code> makes it a knowledge base. It writes one file and commits nothing.", QS("install", "kb init", keep=[r"^wrote", r"next:"]))}""")}
{beat("recover", 2, "Recover what the project knows", f"""      <p>A new session reads a brief, not the whole project. harbor already holds a decision, accepted in review, that cites two lines of <code>src/ledger.rs</code>; a later commit moved those lines. (Citations into harbor are found through <code>WRITFOLD_KB_REPOS=~/src</code>.)</p>
      {panel("The brief lists the decision and the recent commits, and says a citation has not been checked yet:", QS("recover", "kb brief", keep=[r"^kb ", r"^decision", r"^  why", r"no cached verdict"]))}
      {panel("<code>kb stale</code> checks every citation against Git. The cited lines are still there, two lines lower:", QS("recover", "kb stale"))}
      {panel("Now ask why. Every line of the answer names the file and line it came from, and the moved evidence is flagged:", QS("recover", "kb why"))}""")}
{beat("plan", 3, "Plan and check", f"""      <p>A run is one task. Its plan is a list of steps and the gates each one owes; a gate is a check you define, here the unit tests. Writfold records the steps and the agent does the work.</p>
      {file_panel(".writfold/plans/change.toml")}
      {panel("Start the run with a note, and give it the plan. The repository&rsquo;s policy adds a <code>reflect</code> step at the end of every plan.",
             QS("plan", "--new-run", keep=[r"^run ", r"^checkpoint", r"note:"]), QS("plan", "plan set", keep=[r"^step", r"^plan", r"next:"]))}
      {panel("The agent changes one constant in <code>src/ledger.rs</code> and runs the check. The receipt is tied to the exact bytes it checked; edit them and the gate is owed again.",
             QS("plan", "gate run unit", head=1), QS("plan", "gate status", keep=[r"^gate"]))}
      {panel("A step is recorded done only when every gate it owes is met:", QS("plan", "plan advance", keep=[r"^step", r"^plan", r"next:"]))}""")}
{beat("handover", 4, "Hand it over", f"""      <p>The run&rsquo;s files are plain text in the repository. Write a note for whoever picks it up, then commit and push them with everything else.</p>
      {panel("On the first machine:", QS("handover", "kb checkpoint", keep=[r"^checkpoint", r"note:"]), QS("handover", "git push"))}
      {panel("On another machine, a fresh clone resumes the run: where the plan stands, what is still owed and the last note. <code>--here</code> makes it this session&rsquo;s current run.",
             QS("handover", "git clone"), QS("handover", "--here", keep=[r"^plan", r"^  next", r"^gate", r"^checkpoint", r"note:"]))}""")}
{beat("reflect", 5, "Reflect", f"""      <p>The last step owes a reflection: a note that starts <code>reflection:</code>, and either a proposal or a line that starts <code>no proposal</code>. The gate shows that they were written, not that they are good; a person reads them.</p>
      {panel("The agent records what it learned and proposes one ticket. A proposal is a record not yet written: it waits until you accept or drop it.",
             QS("reflect", "reflection:", keep=[r"^checkpoint", r"note:"]), QS("reflect", "propose ticket", keep=[r"^proposal", r"accept:"]))}
      {panel("The check passes, the last step closes, and the plan says how it finished:",
             QS("reflect", "gate run reflected", head=1), QS("reflect", "plan advance", keep=[r"^plan"]))}
      <p>Nothing is learned automatically and no model is trained. Using past reflections in later runs is <a href="{ISSUES}108">planned</a>.</p>""")}
    <section id="next" class="section" aria-labelledby="next-title">
      <div class="section-heading"><h2 id="next-title">Run it yourself</h2></div>
      <p><a href="https://github.com/writfold-dev/writfold-dev.github.io/blob/main/scripts/examples/story-demo.sh"><code>story-demo.sh</code></a> builds harbor in a scratch directory and runs every command above, in order, with the binary on your <code>PATH</code>. The {guide("tour", "tour")} and the {guide("README", "guides")} go further.</p>
    </section>
  </main>
'''
page("quickstart.html", "Quickstart — Writfold",
     "Writfold in five steps on one demo repository, with real output: install, recover what the project knows, plan and check, hand over to another machine, reflect.",
     "/quickstart.html", quickstart)
