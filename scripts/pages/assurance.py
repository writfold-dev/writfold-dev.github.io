"""Assurance: what is proved, tested and only trusted, and the release status. Built by scripts/build_pages.py, which imports this module."""
from build_pages import *  # noqa: F401,F403  the shared parts: page, pre, shot, file_panel, guide …

# What stands behind each answer, by strength. Every claim links to the law, the guide
# section or the recorded result behind it, in the product repository on main.
MAIN = "https://github.com/writfold-dev/writfold/blob/main/"
LAWS = MAIN + "docs/writfold/laws.md"
def law(anchor, label):
    return f'<a href="{LAWS}#{anchor}">{label}</a>'
def src(path, label):
    return f'<a href="{MAIN}{path}">{label}</a>'
def sect(anchor, label):
    return f'<a href="{GUIDE}assurance.md#{anchor}">{label}</a>'

def block(sid, title, body):
    return f'''
    <section id="{sid}" class="section" aria-labelledby="{sid}-title">
      <div class="section-heading"><h2 id="{sid}-title">{title}</h2></div>
      <div>
{body}
      </div>
    </section>
'''

assurance = f'''  <main id="main" class="wrap" tabindex="-1">
    <section class="hero" aria-labelledby="assurance-title">
      <p class="eyebrow">Assurance</p>
      <h1 id="assurance-title">What is proved,<br><span>and what is only trusted.</span></h1>
      <p class="lede">Writfold says how strong each of its claims is, and where the claim is written down. This holds for the preview {VERSION}. Each claim links to what stands behind it; the detail is in {guide("assurance", "the assurance guide")}.</p>
    </section>
{block("boundary", "The boundary", f"""      <p><strong>Proved.</strong> The decisions (which step is current, whether a gate is met, whether a receipt still holds, whether a guarded call passes) are Rust functions proved in Lean for every input ({sect("proved", "the kernels")}, {src("docs/writfold/laws.md", "the laws")}).</p>
      <p><strong>Model-checked.</strong> The write protocol and the plan protocol, with a crash at any moment, in TLA+ ({src("spec/KbWrite.tla", "KbWrite")}, {src("spec/RunGraph.tla", "RunGraph")}).</p>
      <p><strong>Tested.</strong> Everything that reads files into those decisions; writes are kill-tested ({sect("tested", "the tests")}).</p>
      <p><strong>Trusted.</strong> That the agent cooperates, that hooks fire and that <code>--by</code> names who acted. Model output is not judged ({sect("trusted-not-checked", "what is trusted")}).</p>""")}
{block("unknown", "Partial and unknown answers", f"""      <p>&ldquo;None&rdquo; is said only after the whole universe was read ({law("calculusnone_needs_whole", "none_needs_whole")}); a failed read is <code>unknown</code>, never empty, and never meets a gate ({law("calculusunknown_never_passes", "unknown_never_passes")}). Every such word is listed in {sect("claims-register", "the claims register")}.</p>""")}
{block("receiver", "What a guard can hold", f"""      <p>A guard sees only the calls the host shows it ({sect("limits", "the limits")}). The enforcement point is the receiver: a pre-receive hook lands a push only when <code>handoff check</code> finds a current mechanical pass for every required gate ({guide("receiver", "receiving work")}).</p>""")}
{block("replay", "Results you can rerun", f"""      <p>{src("docs/guide/recipes/ontology-journey.sh", "The ontology journey recipe")} runs on any binary ({guide("ontology-journey", "the journey")}). The instance replay on v0.6.0-dev.60 compared 1,000 generated knowledge bases with the Lean definition and found none differing ({src("fixtures/instance-replay/results/v0.6.0-dev.60.md", "the record")}): bounded testing, not proof ({sect("what-the-replay-checks", "what it checks")}).</p>""")}
{block("preview", f"Preview {VERSION}", f"""      <p>Released {RELEASED}, for Linux x86_64 or WSL2, for one person and their agents. A pre-release: formats and commands may still change.</p>
      <ul class="steps">
        <li><a href="{GUIDE}changes.md">Release notes</a>: what changed in each release</li>
        <li><a href="{RELEASES}">Releases</a>: every binary and its checksum</li>
        <li><a href="{GUIDE}README.md">What is built</a>: the status of each guide</li>
        <li><a href="{MILESTONES}">What is planned</a>: the milestones</li>
        <li><a href="{ISSUES}">Issues</a>: questions and reports</li>
      </ul>""")}
  </main>
'''
page("assurance.html", "Assurance — Writfold",
     "What stands behind Writfold's answers: what is proved in Lean, model-checked in TLA+, tested and only trusted; partial and unknown answers; what a guard can hold; results you can rerun.",
     "/assurance.html", assurance)
