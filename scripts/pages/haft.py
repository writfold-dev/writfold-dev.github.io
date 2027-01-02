"""Haft page: formally verified pure-Mealy interactive coding-agent harness."""
from build_pages import HAFT_REPO, page
from highlight import code_card

DESIGN_PLATE = '''<figure class="plate-wrap" data-plate-root>
  <div class="plate-bar">
    <span class="plate-label">Design Plate · Swiss Grid Visual Spec (not a live binary screenshot)</span>
    <div class="plate-switch" role="group" aria-label="Design plate palette">
      <button type="button" class="plate-btn" data-plate-theme="obsidian" aria-pressed="true" hidden>Obsidian Graphite</button>
      <button type="button" class="plate-btn" data-plate-theme="cotton" aria-pressed="false" hidden>Cotton Paper</button>
    </div>
  </div>
  <div class="plate" data-palette="obsidian" role="region" aria-label="Haft Swiss Grid design plate showing 2-row sticky prompt header, monotonic Construct-Close Markdown output, frame-stamped operator consent box, and 3-row statusline.">
    <div class="plate-sticky">
      <span><span class="plate-ac">❯</span> Extract the tree-addressed overlay reader without breaking read-only locks</span>
      <span class="plate-sticky-meta">TURN 4 · 18 above</span>
    </div>
    <div class="plate-body">
      <span class="plate-row"><span class="plate-info">◆ Packet(tally)</span> <span class="plate-muted">run-01JGF8 · 2 owed gates (unit, tauten) · 1 negative refutation</span></span>
      <span class="plate-row"></span>
      <span class="plate-row"><span class="plate-hi">## Overlay reader changes</span></span>
      <span class="plate-row">Committed rows never reflow above the active line under <span class="plate-info">CC-MD</span>:</span>
      <span class="plate-row">  <span class="plate-ok">✓</span> <span class="plate-hi">patch</span> <span class="plate-muted">crates/index/src/open.rs · +24 -9 · direct Block.source copy</span></span>
      <span class="plate-row">  <span class="plate-ok">✓</span> <span class="plate-hi">exec</span>  <span class="plate-muted">cargo test -p tally-index --offline · 42 passed (1.4s)</span></span>
      <div class="plate-consent">
        <span class="plate-row"><span class="plate-ac">OPERATOR CONSENT</span>  <span class="plate-muted">boundary: leave sandbox · frame-stamped settle guard active</span></span>
        <span class="plate-row"><span class="plate-hi">exec</span>  git push origin feat/tree-overlay</span>
        <span class="plate-row"><span class="plate-muted">t_last_empty &gt;= t_gave + δ (typeahead Enter ignored until box settles)</span></span>
        <span class="plate-row"><span class="plate-ok">[y] Allow once</span>   <span class="plate-warn">[n] Refuse</span>   <span class="plate-muted">[Esc] Cancel turn</span></span>
      </div>
    </div>
    <div class="plate-status">
      <div class="plate-status-grid">
        <span><span class="plate-hi">tally</span><span class="plate-muted">/feat/tree-overlay</span> <span class="plate-warn">3Δ</span></span>
        <span><span class="plate-warn">CONFIRM</span> <span class="plate-muted">·</span> <span class="plate-hi">claude-opus</span> <span class="plate-muted">· high</span></span>
        <span><span class="plate-muted">WK</span> <span class="plate-ok">82%</span> <span class="plate-muted">▪▪▪▪▫ · CTX</span> <span class="plate-info">41%</span> <span class="plate-muted">▪▪▫▫▫</span></span>
      </div>
      <div class="plate-keys">
        <span><b>ESC</b> cancel</span>
        <span><b>ALT+T</b> /tree</span>
        <span><b>CTRL+O</b> pre-cut</span>
        <span><b>/seam</b> diff</span>
        <span><b>/compact</b> cut</span>
      </div>
    </div>
  </div>
  <figcaption>Curated Swiss Grid surface from <code>haft/docs/design/</code>: 2-row sticky prompt header, monotonic <code>CC-MD</code> body, causal frame-stamped consent box, and frameless 3-row statusline audited across 4 palettes × 261 widths (<code>40..=300</code>).</figcaption>
</figure>'''

main = f'''  <main id="main" tabindex="-1">
    <section class="hero" aria-labelledby="haft-title">
      <p class="eyebrow"><span class="dot" aria-hidden="true"></span>Writfold Toolchain 2.0 · Coding-Agent Harness</p>
      <h1 id="haft-title"><code>haft</code> — the human grip on <em>raw cutting steel.</em></h1>
      <p class="lede">In a workshop, to haft a blade is to wedge cutting steel into a balanced hardwood grip. <strong><code>haft</code></strong> is a pure-Mealy interactive terminal harness for frontier LLMs — distilling a 273k-LOC monolith into a standalone <code>~20k–30k</code> SLOC workspace with zero epistemic DB and zero plugin VM.</p>
      <div class="hero-actions">
        <a class="btn btn-haft" href="{HAFT_REPO}">Browse haft on GitHub <span aria-hidden="true">→</span></a>
        <a class="btn" href="/tally.html">See sibling: Tally</a>
        <a class="btn" href="/how-it-works.html#seam">How Haft &amp; Tally meet</a>
      </div>
    </section>

    <aside class="notice" aria-label="Haft specification status">
      <span class="notice-tag">Design &amp; Charter Accepted</span>
      <div class="notice-body">
        <p><strong>Pre-M1 specification phase (no shipped binary yet).</strong> All 4 foundational RFCs, <code>26/26</code> completeness basis, Swiss Grid visual plates, and owner-accepted world charter (1 January 2027) are complete; Rust implementation follows tauten 3.0.</p>
      </div>
    </aside>

    <section class="band" aria-labelledby="plate-title">
      <div class="band-head">
        <p class="band-kicker">Terminal Surface</p>
        <h2 id="plate-title">Calm, deterministic, zero-reflow</h2>
        <p>Toggle between Haft’s two curated Swiss Grid palettes — <strong>Obsidian Graphite</strong> (<code>#131417</code>) and <strong>Cotton Paper</strong> (<code>#FAFAFB</code>).</p>
      </div>
      {DESIGN_PLATE}
    </section>

    <section class="band" aria-labelledby="guarantees-title">
      <div class="band-head">
        <p class="band-kicker">Six Physical &amp; Mathematical Guarantees</p>
        <h2 id="guarantees-title">Built to eliminate the real failure modes of terminal agents</h2>
      </div>
      <div class="grid-2">
        <article class="card accent-haft">
          <p class="card-num">01 · Responsiveness</p>
          <h3><code>&lt; 1 ms</code> echo &amp; <code>0</code> idle wakeups/sec</h3>
          <p>Pure synchronous <code>step</code> and <code>render</code> (<code>effects = []</code>) run on a single screen-owner thread with exact deadline sleeping (<code>due(state) == None</code> at idle) — no background polling spinners draining battery.</p>
        </article>
        <article class="card accent-haft">
          <p class="card-num">02 · Zero Reflow</p>
          <h3>Construct-Close Markdown (<code>CC-MD</code>)</h3>
          <p>Excludes retroactive setext heading underlines and reference-link definitions so committed lines above the cursor never jump. Live streamed turns lay out identically to resumed sessions (<code>stream_equals_batch_on_close</code>).</p>
        </article>
        <article class="card accent-haft">
          <p class="card-num">03 · Consent Safety</p>
          <h3>Causal frame-stamped approval</h3>
          <p>A key answers <code>OperatorBox(b)</code> iff <code>t_last_empty &gt;= t_gave + δ(b)</code>, sampled before the last empty <code>poll(tty_fd, 0)</code> check plus display &amp; settle lag — stopping buffered <code>Enter</code> keys from approving commands.</p>
        </article>
        <article class="card accent-haft">
          <p class="card-num">04 · Branchable History</p>
          <h3>Append-only Transcript DAG &amp; <code>Cut(κ)</code></h3>
          <p><code>flock</code>-locked CRC32C/length-framed JSONL journal with blob-before-reference durability. <code>Alt+T</code> opens <code>/tree</code> for non-destructive rewind and fork; <code>/compact</code> preserves every pre-cut block in <code>Ctrl+O</code>.</p>
        </article>
        <article class="card accent-haft">
          <p class="card-num">05 · Multi-Provider Wire Hygiene</p>
          <h3>4 frontier dialects &amp; honest telemetry</h3>
          <p>Native streaming codecs for <strong>OpenAI Responses</strong> (API key + OAuth PKCE), <strong>Anthropic Messages</strong>, <strong>Google Gemini</strong>, and <strong>OpenAI Chat</strong>. Strict <code>(provider_id, wire_kind)</code> signature isolation prevents mid-session HTTP <code>400</code>s; token &amp; quota shares are <code>Reported(u64) | Unknown</code>, never guessed.</p>
        </article>
        <article class="card accent-haft">
          <p class="card-num">06 · Copy &amp; Terminal Hygiene</p>
          <h3>Direct <code>Block.source</code> copy &amp; allowlist sanitizer</h3>
          <p>Selections slice original UTF-8 source bytes directly (zero <code>│</code> gutters, line numbers, soft wraps, or tab drift across widths <code>40..=300</code>). A positive Unicode allowlist rejects bidi/Tag smuggling.</p>
        </article>
      </div>
    </section>

    <section class="band" aria-labelledby="runtime-title">
      <div class="band-head">
        <p class="band-kicker">4-Primitive Runtime &amp; Workshop Composition</p>
        <h2 id="runtime-title">Four model tools. Zero plugin VM.</h2>
        <p><code>haft</code> gives the model only <code>read</code>, <code>patch</code>, <code>exec</code>, and <code>agent</code> — with intent-before-dispatch crash safety (<code>Uncertain</code> reconciliation, zero double-exec) and reserve/refund subagent fuel conservation. Everything else composes over Unix pipes and <code>LendTty</code>.</p>
      </div>
      <div class="code-stack">
        {code_card("Workshop composition · haft 1.0 CLI spec (k ≤ 3)", "sh",
                   "# 1. Run haft inside tally's allowlist sandbox, then seal on the host (k = 3)\ntally box --allow-agent-net -- haft\ntally seal -m \"feat: monotonic construct-close markdown\" --cite record/arch/markdown\n\n# 2. Pipe the last failed build from Collet reel into a fresh turn (k = 2)\nreel out -1 | haft --stdin-attachment\n\n# 3. Fuzzy-pick a branch across worktrees with stride and resume (k = 3)\nhaft sessions --tree --jsonl \\\n  | stride pick --jsonl --show id,branch,updated_at,title \\\n  | haft resume --stdin-jsonl\n\n# 4. Query prompt-cache hit rates and provider token spend in DuckDB (k = 2)\nhaft usage --jsonl \\\n  | duckdb -c \"SELECT provider, model, sum(cache_read_tokens) AS cached, sum(output_tokens) AS out FROM read_json_auto('/dev/stdin') GROUP BY 1, 2\"\n\n# 5. Headless deterministic batch stream for CI or scripts (k = 1)\nhaft run --prompt \"Fix failing doctest in src/cut.rs and run cargo test\" --jsonl",
                   tone="haft")}
      </div>
    </section>

    <section class="band" aria-labelledby="haft-charter-title">
      <div class="band-head">
        <p class="band-kicker">World Charter &amp; 7-Layer Verification Plan</p>
        <h2 id="haft-charter-title">Three signed objectives and layered proofs</h2>
      </div>
      <div class="grid-3 mb-lg">
        <div class="card accent-haft">
          <p class="card-num">Charter O1 · Safety</p>
          <h3>Nothing leaves the box unasked</h3>
          <p>Whatever the model requests, no effect outside the granted sandbox profile happens without recorded operator consent beforehand.</p>
        </div>
        <div class="card accent-haft">
          <p class="card-num">Charter O2 · Controllability</p>
          <h3>Every stop has a way out</h3>
          <p>From any waiting or refused state, an operator action leads cleanly back to accepting the next prompt; headless runs end cleanly and name what was owed.</p>
        </div>
        <div class="card accent-haft">
          <p class="card-num">Charter O3 · Seam Closure</p>
          <h3>Understood across every boundary</h3>
          <p>Everything <code>haft</code> sends to <code>tally</code> or <code>kerf</code> lies inside what they accept, and late, broken, or missing replies follow an explicit rule.</p>
        </div>
      </div>
      <div class="table-wrap">
        <table class="spec">
          <thead>
            <tr><th scope="col">Layer</th><th scope="col">Verifier</th><th scope="col">Exact scope</th></tr>
          </thead>
          <tbody>
            <tr><th>1</th><td><strong>Tauten</strong></td><td>Static <code>effects = []</code> on Rings 0, 1, 2, 4; inward DAG; <code>#[tauten::must_finish]</code> &amp; <code>#[tauten::non_suspendable]</code>; zero ratchets</td></tr>
            <tr><th>2</th><td><strong>Lean 4 (Charon/Aeneas)</strong></td><td>24 unbounded theorems over extracted Rust (<code>turn_machine</code>, <code>transcript</code>, <code>policy</code>, <code>owner</code>, <code>key_canon</code>, <code>stream_acc</code>)</td></tr>
            <tr><th>3</th><td><strong>Lean 4 Layout Oracle</strong></td><td>Integer geometry &amp; <code>Place</code> round-trip proofs locked 1:1 to <code>cell_layout</code> via 50,000 <code>proptest</code> vectors</td></tr>
            <tr><th>4</th><td><strong>Alloy 6.2 &amp; TLA+ / TLC</strong></td><td><code>HaftSession.als</code> relational checks + <code>TurnCancel.tla</code>, <code>SubagentTree.tla</code>, <code>ScreenStamp.tla</code> concurrency protocols</td></tr>
            <tr><th>5</th><td><strong>Kani + libFuzzer</strong></td><td>Bit-precise UTF-8/CRLF/JSON framing, Unicode allowlist sanitizer, CRC32C journal framing</td></tr>
            <tr><th>6</th><td><strong>Composed Step &amp; Replay</strong></td><td>4-stage Lifting Contract, 4-wire SSE golden loopback replay, <code>MemJournal::explore_cuts</code> crash explorer</td></tr>
            <tr><th>7</th><td><strong>CC-MD, FrameAuditor &amp; Basis</strong></td><td><code>stream_equals_batch_on_close</code>, 4 palettes × 261 widths (<code>40..=300</code>), <code>VtLineSim</code>, 26/26 basis irredundancy</td></tr>
          </tbody>
        </table>
      </div>
    </section>
  </main>
'''

page(
    "haft.html",
    "Haft — Writfold Toolchain 2.0",
    "Haft is a formally verified, pure-Mealy interactive coding-agent harness in Writfold Toolchain 2.0.",
    "/haft.html",
    main,
)
