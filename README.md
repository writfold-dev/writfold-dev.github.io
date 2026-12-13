# Writfold website

The pre-release introduction to Writfold at **writfold.dev**. Plain HTML and CSS with a small local theme script; no third-party requests, analytics, dependency installation or product build. One self-hosted subset font draws the terminal captures. The source files are the publication input. The folded-W assets are unchanged copies of Writfold's brand files.

## Pages

Four pages, and the detail on GitHub. The site is a short introduction; the product's guides (`docs/guide/*.md` in the Writfold repository, read on GitHub) are the documentation, and the pages link to them rather than restate them.

- `index.html`: the overview, under 450 words: the hero and install line, the journey as one strip of links into Concepts, one real excerpt (a fresh clone resuming the run), Remember, Verify and Improve in a sentence each, and a preview line. No terminal frame or font.
- `quickstart.html`: one demo repository, `harbor`, and one run, "Batch ledger writes", in five beats (install and start, recover knowledge, plan and check, hand over, reflect), each with real, trimmed output of the release binary.
- `concepts.html`: the model in five anchors (`#knowledge`, `#execution`, `#evidence`, `#continuity`, `#improvement`), each one short paragraph and links to its guides; the ladder drawing and the one `writfold watch` capture.
- `assurance.html`: what is proved, model-checked, tested and only trusted, partial and unknown answers, what a guard can hold, results a reader can rerun, and the release status (`#preview`). Every claim links to the law, guide section or recorded result behind it.
- `install.sh`: the installer, served as `https://writfold.dev/install.sh` (see "Releasing the installer").
- `404.html`: the missing-page response.

Old addresses (`how.html`, `how/*.html`, `status.html` and earlier stubs) were deleted on 3 December 2026 by the owner's decision, not redirected. The release log, roadmap, what runs today and the FAQ are not on the site: release notes are `docs/guide/changes.md`, what is built is the status column of `docs/guide/README.md`, and what is planned is the GitHub milestones.

Describe only exercised capabilities as running; anything planned is a link to its issue or left out.

## Writing pages

The HTML pages are written by `scripts/build_pages.py` from shared parts (head, header, footer, `page`, `pre`, `shot`, `file_panel`, the 404 page) and four page sources, `scripts/pages/{home,quickstart,concepts,assurance}.py`, with syntax highlighting from `scripts/highlight.py`. Highlighting happens here, at authoring time; the site loads no highlighting script.

```sh
python3 scripts/build_pages.py
```

Edit a page's copy in `scripts/pages/<name>.py`, run the script, and review the HTML it writes. The committed HTML is still the publication input: packaging and publishing never run these scripts.

- Code panels take a language: `session` (lines starting with `$ ` are commands, the rest is `writfold` output), `shell`, `toml` or `md`.
- The quickstart follows one demo repository, `harbor`, whose files are kept at their real paths in `scripts/examples/story/harbor/`; a file panel reads them from there. Output panels are never typed: `shot()` cuts them from `scripts/examples/story/output/<beat>.site.txt`, a command missing from the capture stops the build, and lines left out become `…`. To refresh after a release changes what the binary prints: `sh scripts/examples/story-demo.sh DIR OUT` with the release `writfold`, `git` and `cargo` on PATH (DIR must not exist), then `python3 scripts/examples/story-trim.py OUT`, copy `OUT/<beat>.site.txt`, `OUT/version.txt` and `OUT/checkpoint.md` into `scripts/examples/story/output/`, and rebuild. The page names the release from `version.txt`. A change to a repository file is made in `story/harbor/` and the demo run again; the demo stops if `writfold kb lint` does not read the repository clean.
- A command with a Copy button is written with `copy_line`. `assets/copy.js` shows the button only when the clipboard is usable; without JavaScript the command is plain selectable text.
- Output shown as real must be real: run the command with the release binary against an invented demo knowledge base and paste what it printed, shortening only run IDs, digests and paths with `…`. Anything drawn rather than printed is captioned "Illustration" (invented content) or "From real output" (a drawing of real output).
- The release the site describes is `VERSION` and `RELEASED` at the top of `scripts/build_pages.py`, and `product_release` in `scripts/package.py`. A release sets `VERSION` and `RELEASED` and nothing else in the copy; `scripts/release site` in the product repository then stamps the installer pins, `product_release` and the social card. Page copy changes at a release only when a command shown on a page prints something different.

### Terminal captures

A captured `writfold watch` frame is the `<span>` fragment the capture tool writes, kept as `scripts/frames/home.html` (shown on Concepts, the only page that loads the terminal font). To publish a new capture, replace the file, adjust its `FRAME_LABELS` entry in `scripts/build_pages.py` if the picture changed, and run the script again. Captions carry the `Captured` chip and say the knowledge base is a test fixture.

Every cell of a frame is drawn with one font, Writfold Term: a subset of DejaVu Sans Mono (regular and bold, about 8 KB each) in `assets/term-*.woff2`, with its licence in `assets/term-LICENSE.txt`. A system monospace lacks some of the symbols a frame uses, and a fallback glyph of another width moves every column after it. The characters the font holds are listed in `scripts/term_glyphs.py`; `build_pages.py` refuses a frame that uses any other character, or any style other than regular and bold. To add a character, extend that list and run `python3 scripts/build_term_font.py` (needs `fontTools`, `brotli` and the DejaVu fonts; authoring time only).

## Serve locally

From this checkout:

```sh
python3 -m http.server 8080 --bind 127.0.0.1
```

Open `http://127.0.0.1:8080/`. This development server exposes repository files; do not bind it to a public interface. It does not emulate GitHub Pages' custom missing-page behavior: inspect `/404.html` directly, then check an unknown URL after deployment.

## Review and package

After changing site content, regenerate the content manifest and package the files:

```sh
rm -rf _site
python3 scripts/package.py --refresh-manifest
python3 -m http.server 8081 --bind 127.0.0.1 --directory _site
```

`_site/` must not already exist; the script refuses to replace it. The script copies only a fixed public allowlist (`FILES` in `scripts/package.py`) and writes its SHA-256 manifest. It does not render docs, run Rust, fetch content or copy other repository files. Without `--refresh-manifest`, it refuses bytes that differ from the committed manifest. Commit `content-manifest.json` with the source change, and add any new published file to the allowlist. For an out-of-tree artifact, pass `--output /absolute/path/to/new-artifact`.

Before publishing, check:

- every internal link and anchor resolves, IDs are unique and every budget holds (`python3 scripts/check_site.py --check`, which `scripts/package.py` also runs); the HTML is well-formed;
- the four pages at 1440 and 360 pixels wide, in light and dark, with no horizontal overflow, the code panels and the install command included, and the box borders of each terminal capture in straight columns;
- the System, Light and Paper Dark theme choices, disabled JavaScript, 200% text zoom, and the keyboard skip link and focus;
- the packaged artifact in `_site/`, not only the working tree.

These are website checks, not product qualification.

## Size budgets

`scripts/check_site.py` measures the published files (the allowlist in `scripts/package.py`) offline, with the standard library only:

```sh
python3 scripts/check_site.py --report    # prints the table, writes budget-report.json (not committed)
```

Per file it gives raw and gzip bytes (`gzip -9`, no timestamp) and, for each substantive page, the words visible inside `<main>` with `<pre>`, `<script>` and `<style>` left out. Totals: pages, page bytes, words, CSS, JS, fonts, the social image, the installer, the whole allowlist, the cold home visit (the gzip sum of `index.html` and every local file it loads, the social image left out) and the generator (`scripts/*.py` and page sources; capture tooling under `scripts/examples/` and `scripts/frames/` and the checker itself are listed apart). The limits are in `budgets.json`. `budget-baseline.json` is the report at the v0.6.0-dev.63 site commit, before the compact site.

`--check` refuses (exit 1): a total or a page over its limit, a substantive page with no budget, a broken internal link or anchor, a duplicate ID, a load from another origin, and a file in `assets/` that is unlisted or that nothing references. An exception is a row in `budgets.json` under `exceptions`: `{"file": "concepts.html" or "totals", "measure": "raw", "limit": N, "reason": "…"}`; a row without a reason is itself refused. `scripts/package.py` runs the same check before it copies anything, so `scripts/release site` and the `pages.yml` workflow refuse alike. `python3 scripts/test_check_site.py` plants an oversized page, an unlisted asset and a broken anchor in copies of the site and expects both the check and `package.py` to refuse each.

## Releasing the installer

`install.sh` installs one release by default, named by two lines at its top: `WRITFOLD_DEFAULT_VERSION` and `WRITFOLD_DEFAULT_SHA256`. For that version the downloaded binary must match both the release's `.sha256` file and the checksum pinned in the script, so a swapped release asset is refused. Stamp both lines at each release, after the release assets exist and their re-downloaded copies have passed `sha256sum -c` (a script published ahead of its release refuses to install):

```sh
v=0.5.0-dev.10                      # the new release, without the leading v
sha=$(cut -d' ' -f1 /path/to/downloaded/writfold-x86_64-linux-musl.sha256)
sed -i -e "s/^WRITFOLD_DEFAULT_VERSION=.*/WRITFOLD_DEFAULT_VERSION=\"$v\"/" \
       -e "s/^WRITFOLD_DEFAULT_SHA256=.*/WRITFOLD_DEFAULT_SHA256=\"$sha\"/" install.sh
git diff --stat install.sh          # expect exactly 2 lines changed
```

Then:

1. Set `VERSION` in `scripts/build_pages.py` to the same release and run it. It stops if `install.sh` pins a different version, so the manual steps on the page and the installer cannot disagree.
2. Run `bash scripts/test_install.sh` (offline: a fake release on a local server, an emptied environment, a fake `claude`).
3. Check `sh install.sh --dry-run` shows the new version, and `sh install.sh --no-plugin --prefix "$(mktemp -d)"` installs it and reports the new `writfold --version`.
4. Package and publish as below, then confirm `curl -s https://writfold.dev/install.sh | sha256sum` equals the digest of `_site/install.sh`.

## Social card

`scripts/mark.py` defines the pleated W with a copper corner. The home page and both header icons use the same folds. `python3 scripts/brand.py` (authoring only, Pillow 13 and DejaVu fonts) renders the SVGs, the 1200×630 social card and [`writfold-avatar.png`](writfold-avatar.png), a 1024px square for the GitHub organization. The avatar stays out of the site package. When changing the headline, update `ALT` in `scripts/build_pages.py`; run that script and repackage. The product's `scripts/release` independently checks the two-digit version stamp before replacing it.

`scripts/diagrams.py` draws the Harbor ontology sequence on Concepts. Small inline illustrations share the site palette; the ordered list and its selectable labels reflow without scaling text.

## Publish with GitHub Pages

1. Review and commit the static source, manifest, packaging script and workflow on `main`. Push only with publication authorization.
2. The repository's Pages source is **GitHub Actions** and its custom domain is **writfold.dev**. `CNAME` alone does not configure Pages. Preserve the existing DNS and domain verification.
3. The `github-pages` environment is protected by the publication approver and limited to `main`. The workflow checks that the nominated full SHA is a commit on `main`; environment approval is the publication boundary, not the manifest.
4. Manually run **Publish reviewed static site** from `main` with the full reviewed site commit SHA. A push alone does not deploy. The workflow checks commit ancestry and content hashes, packages those exact bytes, uploads and deploys. It does not build the product or generate documentation.
5. Check the deployment, HTTPS, apex and `www` behavior, root and anchor routes, a real missing URL, asset caching and external links. Record the site SHA and manifest with the Pages run. Keep the previous approved commit for rollback; dispatch its SHA to republish.

A website deployment does not release or qualify any Writfold build.

## Design

The wordmark uses Writfold's original folded-W icons. An inline illustration on the overview repeats the fold on a stack of pages. The headings, body and commands use local system typefaces; only the captured terminal frame needs a font download.

The light and dark colours in `assets/site.css` are paired roles from [Alder Linux's design tokens](https://github.com/alderlinux/alderlinux.github.io/blob/main/site/assets/tokens.css) (MIT). Paper, ink, green and copper follow `color-scheme` through `light-dark()`. The terminal capture keeps the program's own colours. When updating `--paper`, also update the theme-colour metadata in `scripts/build_pages.py` and `assets/theme.js`.

System follows the operating system's light or dark setting. The native Theme control offers System, Light and Paper Dark; `assets/theme.js` stores an explicit choice in local storage, and choosing System clears it. With JavaScript disabled the control stays hidden and the system theme still works. If storage is unavailable, the choice applies to the current page only.

Code panels use static HTML highlighting written by `scripts/highlight.py`, not a client-side parser. The overview excerpt wraps on narrow screens. Quickstart panels and the terminal frame scroll sideways to preserve line breaks and column alignment.

## License

The product and this website use the MIT license. `LICENSE.txt` is included in the published artifact.
