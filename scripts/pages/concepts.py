"""Concepts: the model in five anchors, in the journey's order. Built by scripts/build_pages.py, which imports this module."""
from build_pages import *  # noqa: F401,F403  the shared parts: page, pre, shot, file_panel, guide …
import diagrams

# One model in five parts, in the order of the quickstart's journey. Each part is one
# short paragraph and links to the guides that hold the detail.
def part(sid, eyebrow, title, body, figure, links):
    return f'''
    <section id="{sid}" class="section" aria-labelledby="{sid}-title">
      <div class="section-heading"><p class="eyebrow">{eyebrow}</p><h2 id="{sid}-title">{title}</h2></div>
{body}
      {figure}
      {more(*links, lead="The guides")}
    </section>
'''

concepts = f'''  <main id="main" class="wrap" tabindex="-1">
    <section class="hero" aria-labelledby="concepts-title">
      <p class="eyebrow">Concepts</p>
      <h1 id="concepts-title">Knowledge, a plan,<br><span>and evidence that holds.</span></h1>
      <p class="lede">Writfold keeps what a project knows, what an agent is doing and what has been checked as plain files in Git. Every answer it gives is computed from those files, the same on every machine. This page is the model behind the <a href="/quickstart.html">quickstart</a>, in five parts.</p>
    </section>
{part("knowledge", "1 / Knowledge", "Your project&rsquo;s words, in four rungs", """      <p>Records (decisions, tickets, assets and the links between them) are plain files; a local index derived from them can always be rebuilt, and every answer names the file and line it came from. You can declare your own vocabulary in four rungs: a <strong>taxonomy</strong> of kinds, an <strong>ontology</strong> of relations and lifecycles, the <strong>knowledge base</strong> of records, and <strong>guardrails</strong> that hold them. A record that does not fit is flagged; a write that would not fit is refused.</p>""",
     f'<figure class="diagram-figure">{diagrams.ladder()}<figcaption><span class="chip chip-parts">Harbor example</span> Kinds and relations live in <code>.writfold/vocabulary/</code>, gates in <code>.writfold/gates/</code>. The inventory holds the records. <a href="{DOCS}/ontology-journey.md">Follow the example →</a></figcaption></figure>',
     [guide("ontology-ladder", "the ontology ladder"), guide("vocabulary", "vocabulary"), guide("kb-layout", "the knowledge base layout")])}
{part("execution", "2 / Execution", "A plan of steps that owe gates", """      <p>A <strong>run</strong> is one task. Its <strong>plan</strong> is a list of steps, and each step owes <strong>gates</strong>: checks you define. A step is done only when its gates are met, and every read folds the run&rsquo;s files into the same plan on any machine. Your <strong>policy</strong> says what counts, a <strong>skill</strong> can add steps, a <strong>guard rule</strong> can hold a command such as <code>git commit</code> (a guard, not a lock), and a <strong>delivery mode</strong> checks a draft before you post it. Writfold runs no model and sends nothing.</p>""",
     f'<figure class="example"><figcaption><span class="chip chip-today">Captured</span> <code>writfold watch</code> on a test fixture. Drawn in a subset of DejaVu Sans Mono (<a href="/assets/term-LICENSE.txt">licence</a>).</figcaption>{frame("home")}</figure>',
     [guide("run-graph", "plans"), guide("gates", "gates"), guide("policy", "policy"), guide("skills", "skills"), guide("hooks", "guard rules"), guide("delivery-modes", "delivery modes"), guide("watch", "watch")])}
{part("evidence", "3 / Evidence", "Receipts tied to bytes", """      <p>A gate&rsquo;s <strong>receipt</strong> is tied to the exact bytes it checked; edit them and it is <code>stale</code>. A statement shows as attested and a waiver as waived, never as passed, and a check that could not run is <code>unknown</code>. A <strong>citation</strong> pins a source to a commit and a digest of its lines, and <code>kb stale</code> says whether it is fresh, moved, changed or gone.</p>""",
     "",
     [guide("gates", "gates"), guide("validation", "validation"), guide("assets", "what a citation points at")])}
{part("continuity", "4 / Continuity", "Runs that survive the session", """      <p>Each agent session works in its own run. A <strong>checkpoint</strong> is a note for whoever picks the run up; push the run&rsquo;s files with the code and a fresh clone resumes it with <code>kb resume</code>. Evidence not worth curating can live in an <strong>attached store</strong>, cited at the commit it names.</p>""",
     "",
     [guide("hooks", "sessions and hooks"), guide("stores", "attached stores"), guide("feeding-back", "writing records")])}
{part("improvement", "5 / Improvement", "Reflection a person reviews", f"""      <p>A run can end with a <strong>reflection</strong> and up to three <strong>proposals</strong>, records not yet written that wait for you to accept or drop them. The gate shows a reflection was written, not that it is good. Nothing is learned on its own; using past lessons in later runs is <a href="{ISSUES}108">planned</a>.</p>""",
     "",
     [guide("feeding-back", "writing records and reflection"), guide("skills", "the writfold:evaluate skill")])}
  </main>
'''
page("concepts.html", "Concepts — Writfold",
     "The model behind Writfold in five parts: knowledge in your own words, a plan of steps that owe gates, evidence tied to bytes, runs that survive the session, and reflection a person reviews.",
     "/concepts.html", concepts)
