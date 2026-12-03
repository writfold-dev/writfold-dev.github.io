"""The overview: the hero, the journey, one real excerpt. Built by scripts/build_pages.py, which imports this module."""
from build_pages import *  # noqa: F401,F403  the shared parts: page, pre, shot, file_panel, guide …

DESC_HOME = ("Writfold keeps a coding agent's knowledge, plans, checks and reflections as plain files in Git, "
             f"so a fresh session on any machine picks the work up and sees what still holds. Preview: {VERSION}.")
JOURNEY = [("knowledge", "Knowledge"), ("execution", "Plan"), ("execution", "Governed execution"),
           ("evidence", "Evidence"), ("improvement", "Reviewed improvement")]
journey = '<span aria-hidden="true"> → </span>'.join(f'<a href="/concepts.html#{a}">{w}</a>' for a, w in JOURNEY)
index = f'''  <main id="main" class="wrap" tabindex="-1">
    <section class="hero" aria-labelledby="hero-title">
      <p class="eyebrow">Git-native project continuity for coding agents</p>
      <h1 id="hero-title">Keep agent work moving<br><span>across sessions.</span></h1>
      <p class="lede">Writfold keeps what a project knows, the plan an agent follows and the evidence of each check as plain files in Git, so a fresh session on any machine can pick the work up and see what still holds.</p>
      <div class="hero-install">
        {copy_line(ONE_LINER, "Install command")}
        <p class="fine-print">Prints its plan first; asks before touching <code>~/.claude</code>. <a href="/quickstart.html">The five-minute quickstart <span aria-hidden="true">→</span></a></p>
      </div>
      <nav class="journey" aria-label="The journey">{journey}</nav>
    </section>

    <section id="resume" class="section" aria-labelledby="resume-title">
      <div class="section-heading"><h2 id="resume-title">A fresh clone resumes the run</h2><p>On another machine, after <code>git clone</code>: where the plan stands, what is still owed and the last note. Real output of <code>writfold {CAPTURED}</code> from <a href="/quickstart.html#handover">the quickstart</a>, trimmed.</p></div>
      {pre("Command and its output", shot("handover", "--here", keep=[r"^plan", r"^  next", r"^gate", r"^  note:"]))}
    </section>

    <section id="what" class="section" aria-labelledby="what-title">
      <div class="section-heading"><h2 id="what-title" class="visually-hidden">What it does</h2></div>
      <div class="two-up cols-3">
        <div class="capability"><h3>Remember</h3><p>A session reads a short brief and the run&rsquo;s last note, and every answer names the file and line it came from. <a href="/concepts.html#continuity">Continuity</a></p></div>
        <div class="capability"><h3>Verify</h3><p>Each check leaves a receipt tied to the bytes it checked, and what is done, owed or stale is computed from Git. <a href="/assurance.html">Assurance</a></p></div>
        <div class="capability"><h3>Improve</h3><p>A run ends with a reflection and proposals that a person accepts or drops; no model is trained. <a href="/concepts.html#improvement">Reflection</a></p></div>
      </div>
      <p>Git is the source of truth, the local index can always be rebuilt, and it works with your agent: no server, no account, no model of its own.</p>
      <p class="maturity"><span class="badge badge-today">Preview</span> <span><a href="{REL}">{VERSION}</a>, {RELEASED}. Linux x86_64 or WSL2. <a href="{GUIDE}changes.md">Release notes</a> · <a href="/assurance.html#preview">Status</a></span></p>
    </section>
  </main>
'''
page("index.html", "Writfold — Git-native project continuity for coding agents", DESC_HOME, "/", index)
