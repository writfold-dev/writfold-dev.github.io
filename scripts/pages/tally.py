"""Tally page: epistemic ledger & boundary gatekeeper."""
from build_pages import TALLY_REPO, page
from highlight import code_card

main = f'''  <main id="main" tabindex="-1">
    <section class="hero" aria-labelledby="tally-title">
      <p class="eyebrow is-tally"><span class="dot" aria-hidden="true"></span>Writfold Toolchain 2.0 · Epistemic Ledger &amp; Gatekeeper</p>
      <h1 id="tally-title" class="is-tally"><code>tally</code> — notched to <em>what actually ran.</em></h1>
      <p class="lede">A medieval split tally stick was notched and split lengthwise into stock and foil so neither side could alter a claim silently. <strong><code>tally</code></strong> brings that law to Git: every judgment, negative refutation, and test receipt is pinned to content-addressed witnesses, staying zero-friction locally and zero-trust at merge.</p>
      <div class="hero-actions">
        <a class="btn btn-tally" href="{TALLY_REPO}">Browse tally on GitHub <span aria-hidden="true">→</span></a>
        <a class="btn" href="/haft.html">See sibling: Haft</a>
        <a class="btn" href="/how-it-works.html#seam">How Tally &amp; Haft meet</a>
      </div>
    </section>

    <aside class="notice" aria-label="Tally specification status">
      <span class="notice-tag">Spec &amp; Charter Accepted</span>
      <div class="notice-body">
        <p><strong>Design &amp; formal model phase (no shipped binary yet).</strong> The 5 clean-slate RFCs, executable Alloy 6 adversary model, and owner-accepted world charter (1 January 2027) define Tally 1.0; Rust implementation follows tauten 3.0.</p>
      </div>
    </aside>

    <section class="band" aria-labelledby="tiers-title">
      <div class="band-head">
        <p class="band-kicker">Two Operational Tiers</p>
        <h2 id="tiers-title">Zero daily signing friction. Rock-solid merge soundness.</h2>
        <p>Daily coding and local shims never ask for a passphrase or YubiKey. Cryptographic operator authority enters strictly where policy or history changes.</p>
      </div>
      <div class="grid-2">
        <article class="card accent-tally">
          <p class="card-num">Tier 1 · Local Daily Work</p>
          <h3>Zero signing keys, zero prompts</h3>
          <p><code>record</code>, <code>ingest</code>, <code>stale</code>, <code>packet</code>, <code>gate run</code>, <code>seal</code>, and <code>&lt; 15 ms</code> cooperative <code>hook</code> translators run completely locally with zero network I/O and zero signing ceremonies.</p>
        </article>
        <article class="card accent-tally">
          <p class="card-num">Tier 2 · Merge &amp; CI Gate</p>
          <h3>Keyless <code>verify --exec</code> by default</h3>
          <p><code>tally verify origin/main..HEAD --exec</code> re-runs owed gates hermetically on ordinary code PRs with zero local signatures. Detached <code>Operator(base)</code> SSH/GPG signatures are required only when altering Plane-B policy/trust files, pruning Plane A, or issuing <code>HumanAttested</code> / <code>BreakGlassWaiver</code> sign-offs.</p>
        </article>
      </div>
    </section>

    <section class="band" aria-labelledby="primitives-title">
      <div class="band-head">
        <p class="band-kicker">Five Universal Primitives</p>
        <h2 id="primitives-title">Domain-agnostic math — zero hardcoded domain nouns</h2>
        <p>Every project defines its own vocabulary of record kinds and typed link relations in <code>.tally/schema.toml</code>. Rust code implements only five closed mathematical primitives.</p>
      </div>
      <div class="grid-2">
        <article class="card accent-tally">
          <p class="card-num">Primitive 1 · Pin Algebra (Π)</p>
          <h3>4-way <code>SlicePin</code> without false-positive storms</h3>
          <p><code>SlicePin | TreePin | RecordPin | BlobPin | ProductPin</code>. Disjoint edits stay <code>Intact → Yes</code>; same-path or verified Git renames stay <code>Moved → Yes</code>; edited slices or duplicates flip to <code>Unknown</code> (<em>Stale</em>); unrenamed deletions force <code>Gone → No</code>.</p>
        </article>
        <article class="card accent-tally">
          <p class="card-num">Primitive 2 · Judgment DAG (K) &amp; Principals</p>
          <h3>Ordered principals &amp; Kleene fixpoint</h3>
          <p>Unifies open-schema judgments (<code>Reported | Witnessed | HumanAttested</code>) with <code>Mechanical</code> receipts under <code>AgentUntrusted &lt; HostSession &lt; TrustedVerifier &lt; Operator</code>. Order-independent Kleene fixpoint propagates <code>Superseded → Unknown</code> and <code>Retired → No</code>.</p>
        </article>
        <article class="card accent-tally">
          <p class="card-num">Primitive 3 · Single Closure M Admission</p>
          <h3>One mounted set, mandatory negative controls</h3>
          <p>Each obligation declares one glob closure <code>M</code>: owed iff <code>tree(head) ↾ M != tree(base) ↾ M</code>, keyed by portable <code>input_digest</code>. Self-contained <code>[[controls]]</code> (<code>C &gt;= 1</code>) prevent vacuous gate scripts from exiting 0.</p>
        </article>
        <article class="card accent-tally">
          <p class="card-num">Primitive 4 · Two-Plane Git Ledger</p>
          <h3>Plane A grows; Plane B is base-anchored</h3>
          <p><strong>Plane A</strong> holds content-addressed blobs, records, events, runs, and rebase-native commit trailers (zero custom Git notes refs), enforced monotone. <strong>Plane B</strong> (<code>.tally/{{config,schema,trust}}.toml</code>, <code>.tally/gates/*.toml</code>) is guarded by <code>Operator(base)</code> across sequential PRs.</p>
        </article>
        <article class="card accent-tally">
          <p class="card-num">Primitive 5 · Overlay, Projector &amp; Membranes</p>
          <h3>Lock-free reads across 16 worktrees</h3>
          <p>Read verbs open tree-addressed <code>index-&lt;HEAD:.tally&gt;.sqlite</code> strictly <code>SQLITE_OPEN_READONLY</code> (zero <code>CURRENT</code> pointer thrash, <code>&lt; 15 ms</code>), overlaying dirty edits in memory. Allowlist <code>tally box</code>, <code>tally seal</code>, timeless <code>tally verify</code>, and <code>tally why</code> form the two membranes.</p>
        </article>
        <article class="card">
          <p class="card-num">Permanent Exclusions</p>
          <h3>What Tally will never include</h3>
          <p>Zero network authority (<code>"net"</code> forbidden workspace-wide), zero LLM APIs or interactive chat TUIs, zero regex command denylists, zero background daemons, and zero custom query DSLs (use <code>duckdb</code> over <code>tally find --jsonl</code>).</p>
        </article>
      </div>
    </section>

    <section class="band" aria-labelledby="cli-title">
      <div class="band-head">
        <p class="band-kicker">14 Orthogonal Commands · k ≤ 3 Pipes</p>
        <h2 id="cli-title">Designed to compose with Collet, DuckDB, and any agent</h2>
        <p>Every <code>--jsonl</code> verb emits flat <code>Stream&lt;Rec&gt;</code> lines (no outer array wrappers), and source-bearing commands emit <code>collet.loc.v1</code> via <code>--locs</code>.</p>
      </div>
      <div class="code-stack">
        {code_card("Composition examples · tally 1.0 CLI spec", "sh",
                   "# 1. Inspect stale or gone pins in seam and jump into strop (k = 2)\ntally stale --locs | seam --locate=nul | __collet_edit_loc\n\n# 2. Capture terminal failure from reel into .tally/blobs/ CAS & record refutation (k = 3)\nreel out -1 \\\n  | tally ingest --uri reel://last --jsonl \\\n  | tally record --kind invariant --negative --stdin-pin \\\n      --title \"lock-on-read stalls 16 parallel agents\"\n\n# 3. Query open-schema judgments & typed links with DuckDB SQL (k = 2)\ntally find --jsonl \\\n  | duckdb -c \"SELECT kind, modality, count(*) FROM read_json_auto('/dev/stdin') GROUP BY 1, 2\"\n\n# 4. Run ANY coding agent in allowlist containment, seal on host, verify keyless in CI\ntally box --allow-agent-net -- claude\ntally seal -m \"feat: tree-addressed overlay reader\" --cite invariant/lock-on-read-a1b2c3d4e5f6\ntally verify origin/main..HEAD --exec --jsonl",
                   tone="tally")}
      </div>
    </section>

    <section class="band" aria-labelledby="charter-title">
      <div class="band-head">
        <p class="band-kicker">World Charter &amp; Verification Plan</p>
        <h2 id="charter-title">Three signed objectives, six non-overlapping verifiers</h2>
        <p>Tally’s world charter (accepted 1 January 2027) pins three core objectives, backed by a planned 6-verifier matrix where each failure class has one authoritative owner.</p>
      </div>
      <div class="grid-3 mb-lg">
        <div class="card accent-tally">
          <p class="card-num">Charter O1 · Safety</p>
          <h3>Evidence cannot be fabricated</h3>
          <p>Without an enrolled key, no actor can pass off an unattested note as <code>HumanAttested</code> or a never-run check as passed — and honest key rotation never lowers valid records.</p>
        </div>
        <div class="card accent-tally">
          <p class="card-num">Charter O2 · Controllability</p>
          <h3>Recovery from lost or leaked keys</h3>
          <p>From a lost or compromised key, owner operations lead back to a state where only the owner can change policy, and no thief can block recovery.</p>
        </div>
        <div class="card accent-tally">
          <p class="card-num">Charter O3 · Seam Closure</p>
          <h3>Honest contracts with Haft &amp; Kerf</h3>
          <p>Every request and record sent by <code>haft</code> and <code>kerf</code> lies inside what <code>tally</code> accepts, and every reply — or silence — is handled explicitly.</p>
        </div>
      </div>
      <div class="table-wrap">
        <table class="spec">
          <thead>
            <tr><th scope="col">Verifier</th><th scope="col">Failure class owned</th><th scope="col">Planned gate</th></tr>
          </thead>
          <tbody>
            <tr><th>Tauten</th><td>Effect purity (<code>effects = []</code> on Rings 0–2, 4), zero <code>"net"</code> workspace-wide, zero <code>Clock</code> on <code>verify</code>, inward DAG</td><td>Zero ratchets + planted fault tests</td></tr>
            <tr><th>Lean 4</th><td>14 unbounded deductive theorems across all 5 Ring-0 calculi over Aeneas-extracted Rust</td><td>Zero <code>sorry</code>, standard axioms only, <code>&lt; 2 min</code></td></tr>
            <tr><th>Alloy 6</th><td>Temporal multi-PR adversary state machine (<code>TallyAdversary.als</code>): ancestry, Plane-B defense, Plane-A monotonicity</td><td>All checks <code>expect 0</code> + non-vacuity mutants</td></tr>
            <tr><th>TLA+ / TLC</th><td>Multi-worktree crash consistency for <code>OverlayIndex.tla</code> and <code>SealCommit.tla</code></td><td>Models pass + planted mutant configs fail</td></tr>
            <tr><th>Kani + Fuzz + Crash</th><td>Bit-precise boundary parsers, <code>SlicePin</code> UTF-8, detached signatures, <code>MemFs::explore_cuts</code> crash parity</td><td>Zero panics/OOB + RealFs parity</td></tr>
            <tr><th>Basis + E2E</th><td>33/33 workflow completeness (<code>T01–T33</code> at <code>k ≤ 3</code>) and 14-command Tier-1 irredundancy</td><td>Pure BFS + 1-to-1 binary E2E suite</td></tr>
          </tbody>
        </table>
      </div>
    </section>
  </main>
'''

page(
    "tally.html",
    "Tally — Writfold Toolchain 2.0",
    "Tally is a model-free, network-free, Git-native epistemic ledger and boundary gatekeeper in Writfold Toolchain 2.0.",
    "/tally.html",
    main,
)
