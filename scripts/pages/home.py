"""The overview: the hero, the journey, one real excerpt. Built by scripts/build_pages.py, which imports this module."""
from build_pages import *  # noqa: F401,F403  the shared parts: page, pre, shot, file_panel, guide …

DESC_HOME = ("Writfold keeps a coding agent's knowledge, plans, checks and reflections as plain files in Git, "
             f"so a fresh session on any machine picks the work up and sees what still holds. Preview: {VERSION}.")
JOURNEY = [("knowledge", "Knowledge"), ("execution", "Plan"), ("execution", "Governed execution"),
           ("evidence", "Evidence"), ("improvement", "Reviewed improvement")]
journey = ''.join(f'<a href="/concepts.html#{a}">{w}</a>' for a, w in JOURNEY)

# Decorative frontispiece. Inline so that the sheets and the commit line follow the chosen palette.
FOLIO = '''<svg class="folio" viewBox="0 0 480 450" aria-hidden="true" stroke-linejoin="round" stroke-linecap="round">
        <defs>
          <pattern id="dots" width="16" height="16" patternUnits="userSpaceOnUse"><circle cx="8" cy="8" r="1.2" fill="var(--brand)" opacity=".25"/></pattern>
          <pattern id="hatch" width="5" height="5" patternUnits="userSpaceOnUse"><path d="M0 5 5 0" stroke="var(--brand)" opacity=".5"/></pattern>
          <path id="sheet" d="M0 0H288V190H0Z"/>
        </defs>
        <rect x="16" y="16" width="448" height="416" fill="url(#dots)"/>
        <path d="M16 24h16m-8-8v16m424-8h16m-8-8v16M16 424h16m-8-8v16m424-8h16m-8-8v16" stroke="var(--brand)"/>
        <g fill="var(--paper-raised)" stroke="var(--brand)" stroke-width="1.7">
          <g transform="matrix(.97 -.24 .43 .96 55 223)">
            <use href="#sheet" x="-7" y="16" stroke="none" fill="url(#hatch)"/>
            <use href="#sheet" fill="var(--brand)"/>
            <path d="M16 170H272" stroke="var(--paper)" stroke-dasharray="5 5" opacity=".65"/>
          </g>
          <g transform="matrix(.97 -.24 .43 .96 55 165)">
            <use href="#sheet"/>
            <path d="M22 134H262M22 149H160M174 149H236M22 164H86M98 164H195" opacity=".55"/>
            <path d="M0 147H288V0H0Z" fill="url(#hatch)" stroke="none" opacity=".55"/>
          </g>
          <g transform="matrix(.97 -.24 .43 .96 55 107)">
            <path d="M0 0H233L288 55V190H0Z"/>
            <path d="M233 0V55H288Z" fill="var(--accent)"/>
            <g transform="translate(74 0) scale(1.45)" fill="var(--brand)" stroke="none">
              <path d="M14 22H26L37 56L48 38L59 56L70 22H82L64 76H56L48 62L40 76H32Z"/>
              <path fill="var(--accent)" d="M70 22H82L76.7 38H64.7Z"/>
              <path opacity=".18" d="M64.7 38H76.7L59 56Z"/>
            </g>
            <g transform="translate(0 5)" stroke="var(--accent-text)" stroke-width="2.5">
              <path d="M28 156H250M65 156C85 156 83 133 107 133H163C185 133 185 156 204 156" fill="none"/>
              <circle cx="65" cy="156" r="6"/><circle cx="115" cy="133" r="6"/><circle cx="163" cy="133" r="6"/>
              <circle cx="204" cy="156" r="6"/><circle cx="250" cy="156" r="6" fill="var(--accent-text)"/>
            </g>
          </g>
        </g>
      </svg>'''

index = f'''  <main id="main" class="wrap" tabindex="-1">
    <section class="hero overview" aria-labelledby="hero-title">
      <p class="eyebrow">Git-native continuity for coding agents</p>
      {FOLIO}
      <h1 id="hero-title">Keep agent work moving <span>across sessions.</span></h1>
      <p class="lede">Writfold stores project knowledge, plans and check results as plain files in Git. Start a fresh session on another machine and see what&rsquo;s done, what&rsquo;s next and which checks still hold.</p>
      <div class="hero-install">
        <div class="actions"><a class="button" href="/quickstart.html">Five-minute quickstart <span aria-hidden="true">→</span></a><span>Linux x86_64 or WSL2</span></div>
        {copy_line(ONE_LINER, "Install command")}
        <p class="fine-print">The <a href="/install.sh">installer</a> prints its plan first and asks before touching <code>~/.claude</code>.</p>
      </div>
    </section>
    <nav class="journey" aria-label="The journey">{journey}</nav>

    <section id="resume" class="section" aria-labelledby="resume-title">
      <div class="section-heading"><p class="eyebrow">Session handover</p><h2 id="resume-title">A fresh clone resumes the run</h2></div>
      <p>After <code>git clone</code>, pick up the plan and the last note. Here the unit tests passed, but the reflection is still due. Trimmed output of <code>writfold {CAPTURED}</code> from <a href="/quickstart.html#handover">the quickstart</a>.</p>
      {pre("Command and its output", shot("handover", "--here", keep=[r"^plan", r"^  next", r"^gate", r"^  note:"]))}
    </section>

    <section id="what" class="section" aria-labelledby="what-title">
      <h2 id="what-title" class="visually-hidden">What it does</h2>
      <div class="capabilities">
        <div><h3>Remember</h3><p>A session reads a short brief and the run&rsquo;s last note. Every answer names the file and line it came from.</p><a href="/concepts.html#continuity">Continuity</a></div>
        <div><h3>Verify</h3><p>Each check leaves a receipt tied to the bytes it checked. Writfold computes what&rsquo;s done, owed or stale from Git.</p><a href="/assurance.html">Assurance</a></div>
        <div><h3>Improve</h3><p>A run can end with a reflection and proposals that a person accepts or drops. No model is trained.</p><a href="/concepts.html#improvement">Reflection</a></div>
      </div>
      <p>Git is the source of truth. You can rebuild the local index at any time. Writfold works with your agent, without a server, an account or a model of its own.</p>
      <p class="maturity"><span class="chip">Preview</span> <a href="{REL}">{VERSION}</a> · {RELEASED} · <a href="{GUIDE}changes.md">Release notes</a> · <a href="/assurance.html#preview">Status</a></p>
    </section>
  </main>
'''
page("index.html", "Writfold — Git-native project continuity for coding agents", DESC_HOME, "/", index)
