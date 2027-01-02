"""How they compose: monolith-to-split rationale, seam ledger, workshop ecosystem, and honest status."""
from build_pages import HAFT_REPO, LEGACY_VERSION, TALLY_REPO, WRITFOLD_REPO, page

main = f'''  <main id="main" tabindex="-1">
    <section class="hero" aria-labelledby="how-title">
      <p class="eyebrow is-dual"><span class="dot dot-tally" aria-hidden="true"></span><span class="dot dot-haft" aria-hidden="true"></span>Architecture, Seam &amp; Status</p>
      <h1 id="how-title">Why we split the monolith — and how <em>both halves meet.</em></h1>
      <p class="lede">Writfold 1.x proved two ideas worth keeping — Git-anchored checks and a calm terminal harness — while revealing why bundling both in one giant codebase slowed every change down.</p>
    </section>

    <section id="split" class="band" aria-labelledby="split-title">
      <div class="band-head">
        <p class="band-kicker">01 · Monolith → Toolchain 2.0</p>
        <h2 id="split-title">What changed from Writfold 1.x to 2.0</h2>
      </div>
      <div class="table-wrap">
        <table class="spec">
          <thead>
            <tr><th scope="col">Dimension</th><th scope="col">Writfold 1.x (Monolith)</th><th scope="col">Writfold Toolchain 2.0 (<code>tally</code> + <code>haft</code>)</th></tr>
          </thead>
          <tbody>
            <tr>
              <th>Codebase shape</th>
              <td>Single repository bundling core KB, gate engine, crawler, and a <code>273,306</code>-LOC terminal harness.</td>
              <td><strong>Two clean workspaces:</strong> <code>tally</code> (~15k–25k SLOC target) and <code>haft</code> (~20k–30k SLOC target), each with a ~3k–5k SLOC Ring-0 kernel.</td>
            </tr>
            <tr>
              <th>Network &amp; model authority</th>
              <td>Ledger and agent lived side by side; crawler and model wires expanded the trusted surface.</td>
              <td><strong>Hard physical cut:</strong> <code>tally</code> has zero <code>"net"</code> authority and zero LLM APIs; only <code>haft</code> speaks to the 4 frontier model wires.</td>
            </tr>
            <tr>
              <th>Adoption</th>
              <td>Coupled <code>.writfold/</code> conventions and one installer for everything.</td>
              <td><strong>Independent by default:</strong> pair <code>tally</code> with Claude Code, Agy, Pi, or human commits; run <code>haft</code> standalone in any repo without <code>.tally/</code>.</td>
            </tr>
            <tr>
              <th>Signing &amp; daily friction</th>
              <td>Unsigned local receipts resisted mistakes, not PR-level adversaries or policy weakening.</td>
              <td><strong>Two clean tiers:</strong> zero signing prompts locally + keyless hermetic <code>tally verify --exec</code> in CI; detached operator keys only for Plane-B policy/trust or explicit attestations.</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <section id="seam" class="band" aria-labelledby="seam-title">
      <div class="band-head">
        <p class="band-kicker">02 · The Seam Ledger</p>
        <h2 id="seam-title">Exact boundaries between <code>haft</code>, <code>tally</code>, and <code>kerf</code></h2>
        <p>Before writing M1 code, every cross-tool call was audited in a shared seam ledger (<code>tally/docs/family/seam-ledger.md</code>) and both world charters. Open design questions are tracked explicitly rather than glossed over.</p>
      </div>
      <div class="table-wrap">
        <table class="spec">
          <thead>
            <tr><th scope="col">Seam</th><th scope="col">Contract across tools</th><th scope="col">Open charter decisions before M1</th></tr>
          </thead>
          <tbody>
            <tr>
              <th>Handover packet</th>
              <td><code>haft</code> invokes <code>tally packet --jsonl --budget 8192</code> at session start and before <code>/compact</code>.</td>
              <td>Finalize partial-packet handling and explicit <code>tally witness cut</code> handoff on compaction.</td>
            </tr>
            <tr>
              <th>Pre/post-tool hook</th>
              <td><code>&lt; 15 ms</code> external <code>tally hook</code> check returning structured allow or four-part denial (rule, owed, source, next step).</td>
              <td><span class="pill warn">Provisional</span> Neutral request/reply schema; late or broken hook fails closed and reports “did not run”.</td>
            </tr>
            <tr>
              <th>OS containment</th>
              <td><code>tally box</code> provides <code>bwrap</code> + seccomp with read-only <code>.git</code> and <code>.tally</code>.</td>
              <td><span class="pill warn">Contested D2/D6</span> Whether <code>tally box</code> wraps all of <code>haft</code> or wraps each command so <code>haft</code> keeps <code>/dev/tty</code>, journal, and OAuth outside.</td>
            </tr>
            <tr>
              <th>Structured edits &amp; citations</th>
              <td><code>kerf</code> handles concrete-syntax edits and supplies neutral citation records (path, SHA-256, byte span, text).</td>
              <td><span class="pill warn">Provisional</span> Unify <code>kerf</code> span records and rank-checked repin suggestions without tool-specific flags.</td>
            </tr>
            <tr>
              <th>Editor &amp; diff handoffs</th>
              <td><code>collet.loc.v1</code> (<code>--locs</code>) and <code>LendTty</code> hand off <code>/dev/tty</code> cleanly to <code>strop</code> and <code>seam</code>.</td>
              <td><span class="pill ok">Agreed</span> Shared Collet CLI grammar, exit statuses, and <code>path:line:col</code> locations.</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <section id="ecosystem" class="band" aria-labelledby="eco-title">
      <div class="band-head">
        <p class="band-kicker">03 · Workshop Ecosystem</p>
        <h2 id="eco-title">Each tool owns one slot</h2>
        <p>Neither <code>tally</code> nor <code>haft</code> reimplements an editor, diff pager, query engine, or compiler verifier. Each delegates cleanly to its sibling in the personal workshop.</p>
      </div>
      <div class="grid-3">
        <div class="card">
          <p class="card-num">Verification</p>
          <h3><a href="https://tauten.dev">tauten</a></h3>
          <p>Enforces effect purity (<code>effects = []</code>), inward crate DAGs, linear handles, and proof calibration across both <code>tally</code> and <code>haft</code>.</p>
        </div>
        <div class="card">
          <p class="card-num">Terminal instruments</p>
          <h3><a href="https://collet.dev">collet</a> &amp; <a href="https://strop.dev">strop</a></h3>
          <p><code>seam</code> renders diffs, <code>stride</code> picks runs/branches, <code>reel</code> recalls terminal output, <code>gauge</code> watches processes, and <code>strop</code> edits files.</p>
        </div>
        <div class="card">
          <p class="card-num">Syntax &amp; environments</p>
          <h3><code>kerf</code> &amp; <code>gripsack</code></h3>
          <p><code>kerf</code> performs concrete-syntax refactors and span scans; <code>gripsack</code> pins hermetic toolchains and local environments.</p>
        </div>
      </div>
    </section>

    <section id="status" class="band" aria-labelledby="status-title">
      <div class="band-head">
        <p class="band-kicker">04 · Honest Status &amp; Roadmap</p>
        <h2 id="status-title">Where Toolchain 2.0 stands today</h2>
        <p>Both projects follow a strict world-first sequence: decision brief → world charter → objective checks → implementation. <strong>Implementation of <code>tally</code> and <code>haft</code> begins right after tauten 3.0.</strong></p>
      </div>
      <div class="table-wrap mb-lg">
        <table class="spec">
          <thead>
            <tr><th scope="col">Workstream</th><th scope="col">Status</th><th scope="col">What exists right now</th></tr>
          </thead>
          <tbody>
            <tr>
              <th><code>tally</code> specs &amp; charter</th>
              <td><span class="pill ok">Accepted</span></td>
              <td>5 clean-slate RFCs, living model, <code>T01–T33</code> completeness basis, executable Alloy 6 adversary model, owner-accepted world charter (1 Jan 2027; contested rows D2–D7 provisional). <a href="{TALLY_REPO}">Repo →</a></td>
            </tr>
            <tr>
              <th><code>haft</code> specs &amp; charter</th>
              <td><span class="pill ok">Accepted</span></td>
              <td>4 foundational RFCs, <code>26/26</code> completeness basis, curated Swiss Grid design plates, owner-accepted world charter (1 Jan 2027; contested rows D1–D7 provisional). <a href="{HAFT_REPO}">Repo →</a></td>
            </tr>
            <tr>
              <th>Seam ledger</th>
              <td><span class="pill ok">Audited</span></td>
              <td>38 cross-tool contracts mapped across <code>tally</code>, <code>haft</code>, and <code>kerf</code> (12 agreed, 15 silent, 8 contradictions surfaced early for resolution before code).</td>
            </tr>
            <tr>
              <th>Rust crates, proofs &amp; binaries</th>
              <td><span class="pill info">Upcoming</span></td>
              <td>No 2.0 binaries yet. Sequenced after <strong>tauten 3.0</strong> across Milestones <code>1.0-M1</code> through <code>1.0-M5</code>.</td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="callout">
        <h3>Looking for Legacy Writfold 1.x ({LEGACY_VERSION})?</h3>
        <p>The monolithic 1.x codebase stays archived on GitHub at <a href="{WRITFOLD_REPO}">writfold-dev/writfold</a>, and the legacy <a href="/install.sh"><code>install.sh</code></a> script remains intact at <code>https://writfold.dev/install.sh</code> for existing 1.x checkouts. All new design and upcoming 2.0 work lives in <a href="{TALLY_REPO}"><code>tally</code></a> and <a href="{HAFT_REPO}"><code>haft</code></a>.</p>
      </div>
    </section>
  </main>
'''

page(
    "how-it-works.html",
    "How Tally & Haft Compose — Writfold Toolchain 2.0",
    "Why Writfold split its 1.x monolith into tally and haft, how the seam ledger connects them, and where 2.0 implementation stands.",
    "/how-it-works.html",
    main,
)
