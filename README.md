# Writfold Toolchain 2.0 website (`writfold.dev`)

Static HTML, CSS, self-hosted WOFF2 fonts, and minimal progressive-enhancement JavaScript introducing **Writfold Toolchain 2.0** — the split architecture replacing the monolithic 1.x tool with **`tally`** (epistemic ledger & boundary gatekeeper) and **`haft`** (pure-Mealy coding-agent harness).

Zero third-party requests, zero analytics, strict Content-Security-Policy (`default-src 'none'`).

## Pages

- `index.html` — Toolchain 2.0 overview: why the split happened, `tally` + `haft` cards, architecture & data-flow SVG, interactive 6-step end-to-end guided flow, and honest status banner. Source: `scripts/pages/home.py`.
- `tally.html` — Deep dive on **`tally`**: two operational tiers, five universal mathematical primitives, 14 orthogonal commands, world charter objectives (`O1–O3`), and 6-verifier plan. Source: `scripts/pages/tally.py`.
- `haft.html` — Deep dive on **`haft`**: interactive Swiss Grid design plate (Obsidian Graphite / Cotton Paper), six physical & mathematical guarantees, 4-primitive runtime, workshop composition, and 7-layer verification plan. Source: `scripts/pages/haft.py`.
- `how-it-works.html` — Monolith-to-split comparison, the shared seam ledger (`tally` ↔ `haft` ↔ `kerf`), workshop ecosystem (`tauten`, `collet`, `strop`, `kerf`, `gripsack`), honest pre-code status, and legacy 1.x archive note. Source: `scripts/pages/how.py`.
- `quickstart.html` — Redirect stub to `/how-it-works.html#status` so legacy bookmarks stay clean.
- `install.sh` — Legacy Writfold 1.x (`v0.7.0-dev.14`) installer kept intact for existing 1.x users and `scripts/test_install.sh`.
- `404.html` — Missing-page response.

## Build, check, and package

```sh
python3 scripts/build_pages.py
python3 scripts/check_site.py --check
python3 scripts/test_check_site.py
rm -rf _site
python3 scripts/package.py --refresh-manifest
```

`scripts/package.py` verifies `scripts/check_site.py` (budgets, internal links/anchors, unique IDs, zero external origins, allowlisted assets), verifies `CNAME` (`writfold.dev`) and SHA-256 digests in `content-manifest.json`, and copies only the explicit allowlist into `_site/`. `.github/workflows/pages.yml` runs `python3 scripts/package.py` on every push to `main` and deploys `_site/`.

## Serve locally

```sh
python3 -m http.server 8081 --bind 127.0.0.1 --directory _site
```

## Fonts & License

Self-hosted WOFF2 fonts: Newsreader (`Newsreader-OFL.txt`), Inter (`Inter-OFL.txt`), and JetBrains Mono (`JetBrainsMono-OFL.txt`). Website code and content use the MIT license (`LICENSE.txt`).
