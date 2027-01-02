"""Home page: Writfold Toolchain 2.0 (tally + haft), architecture diagram, and interactive 6-step flow."""
from build_pages import HAFT_ICON, HAFT_REPO, LEGACY_VERSION, TALLY_ICON, TALLY_REPO, WRITFOLD_REPO, page
from highlight import code_card

ARCH_SVG = '''<svg class="arch-svg" viewBox="0 0 1040 356" role="img" aria-label="Architecture of Writfold Toolchain 2.0 showing the operator on /dev/tty driving haft, which composes over a typed Unix seam with tally, alongside sibling workshop tools.">
  <defs>
    <marker id="arr-haft" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M1 1.5 8.5 5 1 8.5z" fill="var(--haft)"/>
    </marker>
    <marker id="arr-tally" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M1 1.5 8.5 5 1 8.5z" fill="var(--tally)"/>
    </marker>
    <marker id="arr-soft" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M1 1.5 8.5 5 1 8.5z" fill="var(--soft)"/>
    </marker>
  </defs>

  <!-- Left: Operator + haft -->
  <rect x="16" y="16" width="364" height="248" rx="14" fill="var(--haft-soft)" stroke="var(--haft-border)" stroke-width="1.5"/>
  <rect x="16" y="16" width="364" height="4" rx="2" fill="var(--haft)"/>
  <text x="34" y="48" class="mono" font-size="16" font-weight="700" fill="var(--haft)">haft</text>
  <text x="86" y="48" font-size="12" fill="var(--soft)">Pure-Mealy coding-agent harness</text>

  <rect x="34" y="66" width="328" height="42" rx="8" fill="var(--sheet)" stroke="var(--line)"/>
  <text x="46" y="84" font-size="12" font-weight="600" fill="var(--ink)">/dev/tty · Monotonic CC-MD &amp; Consent</text>
  <text x="46" y="100" class="mono" font-size="10" fill="var(--soft)">&lt;1 ms echo · 0 idle · t_last_empty &gt;= t_gave + δ</text>

  <rect x="34" y="118" width="328" height="42" rx="8" fill="var(--sheet)" stroke="var(--line)"/>
  <text x="46" y="136" font-size="12" font-weight="600" fill="var(--ink)">4 Frontier Wires &amp; Branchable DAG</text>
  <text x="46" y="152" class="mono" font-size="10" fill="var(--soft)">Responses · Messages · Gemini · Chat · CRC32C</text>

  <rect x="34" y="170" width="328" height="42" rx="8" fill="var(--sheet)" stroke="var(--line)"/>
  <text x="46" y="188" font-size="12" font-weight="600" fill="var(--ink)">4-Primitive Execution Runtime</text>
  <text x="46" y="204" class="mono" font-size="10" fill="var(--soft)">read · patch · exec · agent (intent-first)</text>

  <text x="34" y="244" class="mono" font-size="10.5" fill="var(--haft)">Standalone in any repo · ~20k–30k SLOC target</text>

  <!-- Center: Typed Unix Seam -->
  <rect x="424" y="34" width="192" height="212" rx="12" fill="var(--surface)" stroke="var(--line-strong)" stroke-dasharray="5 4"/>
  <text x="520" y="60" text-anchor="middle" class="mono" font-size="11.5" font-weight="700" fill="var(--ink)">TYPED UNIX SEAM</text>
  <text x="520" y="76" text-anchor="middle" font-size="11" fill="var(--soft)">Zero in-process coupling</text>

  <rect x="440" y="92" width="160" height="28" rx="6" fill="var(--sheet)" stroke="var(--line)"/>
  <text x="520" y="110" text-anchor="middle" class="mono" font-size="10.5" fill="var(--tally)">tally packet --jsonl</text>

  <rect x="440" y="128" width="160" height="28" rx="6" fill="var(--sheet)" stroke="var(--line)"/>
  <text x="520" y="146" text-anchor="middle" class="mono" font-size="10.5" fill="var(--tally)">tally hook (&lt;15 ms)</text>

  <rect x="440" y="164" width="160" height="28" rx="6" fill="var(--sheet)" stroke="var(--line)"/>
  <text x="520" y="182" text-anchor="middle" class="mono" font-size="10.5" fill="var(--tally)">tally box (bwrap)</text>

  <rect x="440" y="200" width="160" height="28" rx="6" fill="var(--sheet)" stroke="var(--line)"/>
  <text x="520" y="218" text-anchor="middle" class="mono" font-size="10.5" fill="var(--haft)">collet.loc.v1 / LendTty</text>

  <!-- Connecting Arrows -->
  <line x1="382" y1="106" x2="422" y2="106" stroke="var(--tally)" stroke-width="1.6" marker-start="url(#arr-tally)"/>
  <line x1="618" y1="106" x2="658" y2="106" stroke="var(--tally)" stroke-width="1.6" marker-start="url(#arr-tally)"/>

  <line x1="382" y1="142" x2="422" y2="142" stroke="var(--haft)" stroke-width="1.6" marker-end="url(#arr-haft)" marker-start="url(#arr-tally)"/>
  <line x1="618" y1="142" x2="658" y2="142" stroke="var(--haft)" stroke-width="1.6" marker-end="url(#arr-haft)" marker-start="url(#arr-tally)"/>

  <line x1="382" y1="178" x2="422" y2="178" stroke="var(--tally)" stroke-width="1.6" marker-end="url(#arr-tally)"/>
  <line x1="618" y1="178" x2="658" y2="178" stroke="var(--tally)" stroke-width="1.6" marker-end="url(#arr-tally)"/>

  <!-- Right: tally -->
  <rect x="660" y="16" width="364" height="248" rx="14" fill="var(--tally-soft)" stroke="var(--tally-border)" stroke-width="1.5"/>
  <rect x="660" y="16" width="364" height="4" rx="2" fill="var(--tally)"/>
  <text x="678" y="48" class="mono" font-size="16" font-weight="700" fill="var(--tally)">tally</text>
  <text x="736" y="48" font-size="12" fill="var(--soft)">Epistemic ledger &amp; boundary gatekeeper</text>

  <rect x="678" y="66" width="328" height="42" rx="8" fill="var(--sheet)" stroke="var(--line)"/>
  <text x="690" y="84" font-size="12" font-weight="600" fill="var(--ink)">Pin Algebra (Π) &amp; Judgment DAG (K)</text>
  <text x="690" y="100" class="mono" font-size="10" fill="var(--soft)">SlicePin 4-way · Kleene fixpoint · schema.toml</text>

  <rect x="678" y="118" width="328" height="42" rx="8" fill="var(--sheet)" stroke="var(--line)"/>
  <text x="690" y="136" font-size="12" font-weight="600" fill="var(--ink)">Two-Plane Git Ledger &amp; RO Overlay</text>
  <text x="690" y="152" class="mono" font-size="10" fill="var(--soft)">Plane A grow-only · Plane B signed · RO overlay</text>

  <rect x="678" y="170" width="328" height="42" rx="8" fill="var(--sheet)" stroke="var(--line)"/>
  <text x="690" y="188" font-size="12" font-weight="600" fill="var(--ink)">Single-Closure M Gates, Seal &amp; Verify</text>
  <text x="690" y="204" class="mono" font-size="10" fill="var(--soft)">Zero daily prompts · keyless verify --exec</text>

  <text x="678" y="244" class="mono" font-size="10.5" fill="var(--tally)">Model-free · network-free · works with any agent</text>

  <!-- Bottom: Workshop Siblings -->
  <line x1="520" y1="248" x2="520" y2="282" stroke="var(--soft)" stroke-width="1.4" stroke-dasharray="4 3" marker-end="url(#arr-soft)"/>
  <rect x="16" y="286" width="1008" height="54" rx="10" fill="var(--surface)" stroke="var(--line)"/>
  <text x="36" y="318" class="mono" font-size="11.5" font-weight="700" fill="var(--soft)">WORKSHOP SIBLINGS</text>
  <text x="218" y="318" class="mono" font-size="12" fill="var(--ink)">tauten</text>
  <text x="272" y="318" font-size="12" fill="var(--soft)">verification</text>
  <text x="372" y="318" class="mono" font-size="12" fill="var(--ink)">collet</text>
  <text x="424" y="318" font-size="12" fill="var(--soft)">seam · stride · reel · gauge</text>
  <text x="622" y="318" class="mono" font-size="12" fill="var(--ink)">strop</text>
  <text x="668" y="318" font-size="12" fill="var(--soft)">editor</text>
  <text x="734" y="318" class="mono" font-size="12" fill="var(--ink)">kerf</text>
  <text x="774" y="318" font-size="12" fill="var(--soft)">syntax splice</text>
  <text x="880" y="318" class="mono" font-size="12" fill="var(--ink)">gripsack</text>
  <text x="952" y="318" font-size="12" fill="var(--soft)">envs</text>
</svg>'''

TOUR_STEPS = [
    (
        "1 · Start", "Handover packet", "tally",
        "Step 1 of 6 · Session start (tally → haft)",
        "Start a session with a bounded anti-rot handover",
        "info", "8 KiB · ZERO LLM",
        "When <code>haft</code> opens in a repo with <code>.tally/</code>, it reads <code>tally packet --jsonl --budget 8192</code> from the lock-free tree-addressed overlay (<code>&lt; 15 ms</code>). Cold sessions start with active judgments, negative refutations, and owed gates instead of re-reading scrollback.",
        code_card("Command · Session start", "sh",
                  "# Enter tally's allowlist sandbox and launch haft (k = 2)\ntally box --allow-agent-net -- haft\n\n# Or pick an active run and project its packet directly\ntally run list --active --jsonl \\\n  | stride pick --jsonl --show id,subjects,owed_gates \\\n  | tally packet --stdin-jsonl --budget 8192",
                  tone="tally"),
        code_card("Projected packet · JSONL (illustrative spec)", "jsonl",
                  '{"kind": "packet", "budget_bytes": 8192,\n "complete": true, "run": "run-01JGF8",\n "owed_gates": ["unit", "tauten"],\n "refutations": ["lock-on-read stalls 16 worktrees"],\n "stale_pins": []}',
                  tone="ok", copyable=False),
        "<strong>Why it matters:</strong> The packet projector is budget-monotone and per-run (<code>AckStale(run_id, record_id)</code>), so one session silencing a warning never hides it from the next cold run."
    ),
    (
        "2 · Guard", "Consent & hooks", "haft",
        "Step 2 of 6 · Interactive turn (haft ↔ tally hook)",
        "Zero-reflow streaming, frame-stamped consent, and fast hooks",
        "warn", "CONFIRM · < 15 ms",
        "<code>haft</code> renders Construct-Close Markdown without upward reflow, checks external <code>tally hook</code> rules before tool dispatch, and guards dangerous actions with causal frame-stamped consent (<code>t_last_empty &gt;= t_gave + δ</code>) so buffered typeahead <code>Enter</code> keys cannot approve a command.",
        code_card("Tool boundary · haft runtime", "out",
                  "◆ Packet(tally) loaded · 2 owed gates (unit, tauten)\n\nAgent proposed: exec \"git push origin main\"\n  tally hook  : Deny · rule=egress-protected-branch\n  consent box : waiting settle window (t_last_empty >= t_gave + δ)\n  next step   : run `tally seal` and push to a feature branch",
                  tone="haft", copyable=False),
        code_card("Policy obligation · .tally/gates/unit.toml", "toml",
                  'id = "unit"\nmode = "enforce"\nmount_globs = ["crates/overlay/**", "Cargo.toml", "Cargo.lock"]\n\n[verifier]\nargv = ["cargo", "test", "--workspace", "--offline"]\n\n[[controls]]\n# Negative control: proves the gate actually fails when broken\nname = "planted_failure_fails"\nexpect_exit_nonzero = true',
                  tone="tally"),
        "<strong>Why it matters:</strong> Pre-tool hooks are fast session hygiene (<code>&lt; 15 ms</code>), never the sole security wall; OS containment (<code>tally box</code>) and timeless CI verification enforce the real boundary."
    ),
    (
        "3 · Pin", "Record & refute", "tally",
        "Step 3 of 6 · Negative knowledge (reel → tally)",
        "Notch a failed approach to real bytes so no session retries it",
        "ok", "CAS · SLICEPIN",
        "Instead of letting a dead end vanish in terminal scrollback, pipe the real failure output from Collet <code>reel</code> into <code>tally ingest</code> (portable <code>.tally/blobs/</code> CAS) and record a negative refutation pinned to the exact code slice.",
        code_card("Command · Ingest & record refutation (k = 3)", "sh",
                  "reel out -1 \\\n  | tally ingest --uri reel://last --jsonl \\\n  | tally record --kind invariant --negative --stdin-pin \\\n      --title \"lock-on-read stalls 16 parallel agents\"",
                  tone="tally"),
        code_card("Plane A artifact · immutable content-addressed record", "out",
                  "status:  Active (Reported · zero local signing prompt)\nfile:    .tally/records/invariant/lock-on-read-a1b2c3d4e5f6.md\nblob:    .tally/blobs/sha256/9f/9f8e7d...blob\npin:     SlicePin(crates/index/src/open.rs, bytes 412..890)",
                  tone="ok", copyable=False),
        "<strong>Why it matters:</strong> Daily recording takes zero signing keys or YubiKey prompts. Records live as content-addressed files in Plane A, so parallel worktrees never collide on filenames."
    ),
    (
        "4 · Stale", "Drift caught", "tally",
        "Step 4 of 6 · Pin algebra (tally stale → seam / strop)",
        "Edit a witnessed slice and standing withdraws automatically",
        "warn", "UNKNOWN · STALE",
        "Disjoint edits elsewhere in a file leave a <code>SlicePin</code> <code>Intact → Yes</code>. Editing inside the pinned slice flips it to <code>Modified → Unknown</code> (<em>Stale</em>, never falsely green or refuted), and transitive dependents recompute via monotone Kleene fixed-point iteration.",
        code_card("Command · Inspect stale pins & jump to editor (k = 2)", "sh",
                  "tally stale --locs | seam --locate=nul | __collet_edit_loc",
                  tone="tally"),
        code_card("Pin evaluation · 4-way SlicePin semantics", "out",
                  "open.rs:14:1    Intact   -> Yes      (disjoint edit)\nopen.rs:42:1    Modified -> Unknown  (Stale — review)\nlegacy.rs:9:1   Gone     -> No       (deleted path)",
                  tone="warn", copyable=False),
        "<strong>Why it matters:</strong> <code>Moved → Yes</code> holds strictly within the same path or a verified Git rename; deleting a path without a rename always evaluates to <code>Gone → No</code>, even if matching bytes sit in a fixture."
    ),
    (
        "5 · Seal", "Host commit", "tally",
        "Step 5 of 6 · Host sealing (tally seal)",
        "Seal trailers and hunk manifests without daily signing friction",
        "ok", "PLANE A · TRAILERS",
        "On the host, <code>tally seal</code> drains staged outbox entries (<code>O_NOFOLLOW</code>), commits rebase-surviving <code>Tally-*</code> trailers and content-addressed hunk manifests into Plane A (zero custom Git notes refs), and lets <code>tally why path:line</code> trace decisions across rebases.",
        code_card("Command · Seal & trace history", "sh",
                  "tally seal \\\n  -m \"feat: tree-addressed lock-free overlay reader\" \\\n  --cite invariant/lock-on-read-a1b2c3d4e5f6\n\ntally why crates/index/src/open.rs:42",
                  tone="tally"),
        code_card("Commit trailers · rebase-native Plane A", "out",
                  "feat: tree-addressed lock-free overlay reader\n\nTally-Run:     run-01JGF8\nTally-Cite:    invariant/lock-on-read-a1b2c3d4e5f6\nTally-Hunks:   sha256:4d19c8e2a0f7... (.tally/blobs/)",
                  tone="ok", copyable=False),
        "<strong>Why it matters:</strong> Ordinary code commits require zero local signing ceremonies. Detached <code>Operator(base)</code> keys are needed only for Plane-B policy/trust edits, Plane-A pruning, or explicit attestations."
    ),
    (
        "6 · Verify", "Timeless CI", "tally",
        "Step 6 of 6 · Merge gate (tally verify --exec)",
        "Keyless hermetic verification against base policy",
        "ok", "PASS · TIMELESS",
        "<code>tally verify</code> omits the <code>Clock</code> port entirely. It loads policy and trust roots strictly from <code>origin/main</code>, enforces ancestry, Plane-A monotonicity, and Plane-B <code>Operator(base)</code> guards, then hermetically re-executes every owed gate mounting only <code>tree(head) ↾ M</code>.",
        code_card("Command · Keyless zero-trust CI verification", "sh",
                  "tally verify origin/main..HEAD --exec --jsonl",
                  tone="tally"),
        code_card("Verification verdict · JSONL (illustrative spec)", "jsonl",
                  '{"verdict":"PASS","mode":"exec","clock":"none",\n "ancestry":"ok","plane_a_monotone":true,"plane_b_changed":false,\n "gates":[{"id":"unit","owed":true,"controls":1,"outcome":"Yes"}]}',
                  tone="ok", copyable=False),
        "<strong>Why it matters:</strong> A PR branch cannot weaken its own gates, delete past Plane-A history, or smuggle unpinned files into a gate closure."
    ),
]


def render_tour():
    tabs = []
    panels = []
    for idx, (kicker, title, owner, step_tag, heading, pill_tone, pill_text, lead, left_code, right_code, takeaway) in enumerate(TOUR_STEPS):
        active = " is-active" if idx == 0 else ""
        sel = "true" if idx == 0 else "false"
        tabindex = "0" if idx == 0 else "-1"
        tabs.append(
            f'<button type="button" class="tour-tab{active}" role="tab" aria-selected="{sel}" tabindex="{tabindex}" '
            f'data-step-tab="{idx}" data-owner="{owner}">'
            f'<span class="tour-tab-kicker"><span class="tour-dot {owner}" aria-hidden="true"></span>{kicker}</span>'
            f'<span class="tour-tab-title">{title}</span></button>'
        )
        panels.append(
            f'<article class="tour-panel{active}" role="tabpanel" data-step-panel="{idx}">'
            f'<div class="tour-head"><div><span class="tour-step-tag">{step_tag}</span><h3>{heading}</h3></div>'
            f'<span class="verdict-pill {pill_tone}">{pill_text}</span></div>'
            f'<p class="tour-lead">{lead}</p>'
            f'<div class="tour-grid">{left_code}{right_code}</div>'
            f'<p class="tour-takeaway">{takeaway}</p>'
            f'</article>'
        )
    return (
        '<div class="tour" data-tour>'
        f'<div class="tour-rail" role="tablist" aria-label="End-to-end tally and haft workflow">{"".join(tabs)}</div>'
        f'<div class="tour-panels">{"".join(panels)}</div>'
        '<div class="tour-controls" hidden>'
        '<button type="button" class="tour-btn" data-tour-prev>← Previous</button>'
        '<span class="tour-counter" data-tour-counter>Step 1 of 6</span>'
        '<button type="button" class="tour-btn" data-tour-next>Next →</button>'
        '</div></div>'
    )


main = f'''  <main id="main" tabindex="-1">
    <section class="hero" aria-labelledby="hero-title">
      <p class="eyebrow is-dual"><span class="dot dot-tally" aria-hidden="true"></span><span class="dot dot-haft" aria-hidden="true"></span>Writfold Toolchain 2.0 · Design &amp; Specification</p>
      <h1 id="hero-title">Two sharp tools, instead of <em>one monolith.</em></h1>
      <p class="lede">Writfold 1.x packed a Git ledger, gate runner, and terminal agent into one codebase. <strong>Writfold Toolchain 2.0</strong> splits it along its real physical boundary into <strong><code>tally</code></strong> (the epistemic ledger and merge gatekeeper) and <strong><code>haft</code></strong> (the pure-Mealy coding-agent harness).</p>
      <div class="hero-actions">
        <a class="btn btn-primary" href="#flow">Walk through the 2.0 flow <span aria-hidden="true">→</span></a>
        <a class="btn btn-tally" href="/tally.html">Explore Tally</a>
        <a class="btn btn-haft" href="/haft.html">Explore Haft</a>
      </div>
    </section>

    <aside class="notice" aria-label="Toolchain 2.0 development status">
      <span class="notice-tag">2.0 Spec · Pre-Code</span>
      <div class="notice-body">
        <p><strong>Neither <code>tally</code> nor <code>haft</code> ships a binary yet.</strong> Clean-slate RFCs, owner-accepted world charters (1 January 2027), seam ledger, and Swiss Grid design plates are complete; Rust implementation follows right after <strong>tauten 3.0</strong>. <a href="/how-it-works.html#status">Read full status</a> · <a href="{WRITFOLD_REPO}">Legacy 1.x ({LEGACY_VERSION})</a></p>
      </div>
    </aside>

    <section class="band" aria-labelledby="duo-title">
      <div class="band-head">
        <p class="band-kicker">The 2.0 Split</p>
        <h2 id="duo-title">One ledger for what holds. One grip for the model.</h2>
        <p>Each tool owns one physical domain, runs standalone without the other, and composes over plain Unix pipes and JSONL when used together.</p>
      </div>
      <div class="duo-grid">
        <article class="tool-card is-tally">
          <div class="tool-head">
            <div class="tool-title-wrap">{TALLY_ICON}<span class="tool-name">tally</span></div>
            <span class="tool-role">Ledger &amp; Gatekeeper</span>
          </div>
          <p class="tool-metaphor">“Like a medieval split tally stick, every claim and receipt is notched to content-addressed witness pins in Git.”</p>
          <p class="tool-desc">A model-free, network-free epistemic ledger and zero-trust merge gatekeeper built on five universal mathematical primitives.</p>
          <ul class="tool-points">
            <li><strong>Zero daily signing friction:</strong> local recording, packets, hooks, and sealing need zero signing prompts; CI runs keyless <code>tally verify --exec</code>.</li>
            <li><strong>Automatic staleness:</strong> 4-way <code>SlicePin</code> and Kleene fixpoint withdraw standing when cited slices or premises change.</li>
            <li><strong>Agent-agnostic:</strong> works with <code>haft</code>, <code>claude</code>, <code>agy</code>, <code>pi</code>, or human commits — zero LLM APIs or <code>"net"</code> authority.</li>
          </ul>
          <div class="tool-foot">
            <a class="tool-link" href="/tally.html">Inside Tally →</a>
            <span class="tool-meta"><a href="{TALLY_REPO}">writfold-dev/tally</a> · ~15k–25k SLOC target</span>
          </div>
        </article>

        <article class="tool-card is-haft">
          <div class="tool-head">
            <div class="tool-title-wrap">{HAFT_ICON}<span class="tool-name">haft</span></div>
            <span class="tool-role">Agent Harness</span>
          </div>
          <p class="tool-metaphor">“An LLM plus a shell is raw cutting steel; haft is the wedged hardwood grip on /dev/tty.”</p>
          <p class="tool-desc">A formally verified, pure-Mealy interactive coding-agent harness distilling the 273k-LOC predecessor into six clean crates.</p>
          <ul class="tool-points">
            <li><strong>Monotonic &amp; calm:</strong> <code>&lt; 1 ms</code> keystroke echo, <code>0</code> idle wakeups, Construct-Close Markdown with zero upward reflow.</li>
            <li><strong>Causal operator consent:</strong> frame-stamped <code>t_last_empty &gt;= t_gave + δ</code> stops buffered <code>Enter</code> keys from approving commands.</li>
            <li><strong>4 frontier wires &amp; branchable DAG:</strong> Responses, Messages, Gemini, and Chat with signature isolation, non-destructive rewind, and standalone <code>/compact</code>.</li>
          </ul>
          <div class="tool-foot">
            <a class="tool-link" href="/haft.html">Inside Haft →</a>
            <span class="tool-meta"><a href="{HAFT_REPO}">writfold-dev/haft</a> · ~20k–30k SLOC target</span>
          </div>
        </article>
      </div>
    </section>

    <section class="band" aria-labelledby="arch-title">
      <div class="band-head">
        <p class="band-kicker">Architecture &amp; Data Flow</p>
        <h2 id="arch-title">Zero in-process coupling across the seam</h2>
        <p><code>haft</code> links zero <code>tally</code> crates and opens zero SQLite files. The two programs talk strictly through bounded CLI streams, fast external hooks, OS containment, and Collet location records.</p>
      </div>
      <figure class="arch-frame">
        <div class="arch-scroll">{ARCH_SVG}</div>
        <figcaption class="arch-caption">Data flows cleanly across the typed Unix seam: <code>tally</code> projects context and enforces repository boundaries; <code>haft</code> owns <code>/dev/tty</code>, provider streams, and the session transcript DAG.</figcaption>
      </figure>
    </section>

    <section id="flow" class="band" aria-labelledby="flow-title">
      <div class="band-head">
        <p class="band-kicker">End-to-End Guided Flow</p>
        <h2 id="flow-title">Watch one change move through haft and tally</h2>
        <p>Step through the six stages of a real engineering change — from bounded handover packet to timeless CI verification. Commands and outputs reflect the accepted 2.0 RFC specifications.</p>
      </div>
      {render_tour()}
    </section>

    <section class="band" aria-labelledby="why-title">
      <div class="band-head">
        <p class="band-kicker">Why We Split</p>
        <h2 id="why-title">Smaller kernels, cleaner trust, real composition</h2>
      </div>
      <div class="grid-3">
        <div class="card accent-tally">
          <p class="card-num">01 · Trust boundary</p>
          <h3>The judge never speaks to an LLM</h3>
          <p>Keeping <code>tally</code> 100% network-free and model-free means your merge gate and epistemic ledger share zero credentials, sockets, or provider code with the agent.</p>
        </div>
        <div class="card accent-haft">
          <p class="card-num">02 · Right-sized verification</p>
          <h3>A tenth of the monolith’s footprint</h3>
          <p>Splitting out the 273k-LOC harness lets each Ring-0 kernel stay at ~3k–5k SLOC so Lean 4 proofs, Alloy models, and TLA+ protocols remain fast and auditable.</p>
        </div>
        <div class="card">
          <p class="card-num">03 · Use either half alone</p>
          <h3>No all-or-nothing adoption</h3>
          <p>Pair <code>tally</code> with Claude Code, Agy, or Pi. Run <code>haft</code> in any repository without <code>.tally/</code>. Compose both with <code>collet</code>, <code>strop</code>, <code>kerf</code>, and <code>duckdb</code>.</p>
        </div>
      </div>
    </section>

    <section class="band" aria-labelledby="name-title">
      <div class="callout">
        <h3 id="name-title">About the name &amp; domain (<code>writfold.dev</code>)</h3>
        <p><strong>Writfold</strong> was the name of the 1.x monolith. As the project evolved into two focused tools — <strong><code>tally</code></strong> and <strong><code>haft</code></strong> — we kept <code>writfold.dev</code> as the umbrella home for <strong>Writfold Toolchain 2.0</strong> while each tool builds under its own standalone name and repository. <a href="/how-it-works.html">Read the full split rationale &amp; seam ledger →</a></p>
      </div>
    </section>
  </main>
'''

page(
    "index.html",
    "Writfold Toolchain 2.0 — tally & haft",
    "Writfold Toolchain 2.0 replaces the 1.x monolith with two focused tools: tally (epistemic ledger and boundary gatekeeper) and haft (pure-Mealy coding-agent harness).",
    "/",
    main,
)
