# Writfold website

The pre-release introduction to Writfold at **writfold.dev**. Static HTML, CSS and local scripts for theme selection, copying commands and the interactive terminal mockup. No third-party requests, analytics, dependency installation or product build. The source files are the publication input. The folded-W assets are unchanged copies of Writfold's brand files.

## Pages

Seven pages, and the detail on GitHub. The site is a short introduction; the product's guides (`docs/guide/*.md` in the Writfold repository, read on GitHub) are the documentation, and the pages link to them rather than restate them.

- `index.html`: the harness screens as the hero slider (26 screens, each marked **Design mock** or **Screenshot** and built, partial or planned), the three cards on the harness, and the Core CLI install. Source: `scripts/pages/screens.py` and `harness-scenes.txt`. No frame is a screenshot yet, so every chip reads Design mock.
- `concepts.html` (Harness tour): follow the demo's 5 ms default through a receipt trailer, a pre-tool refusal, a reviewer spawn and a stop refusal. Keep the existing `#knowledge`, `#execution`, `#evidence`, `#continuity` and `#improvement` links. The closing section switches to what Core can do today.
- `harness.html` (Screens): the final design of the harness, decided in the product's `docs/rfcs/2026-12-18-harness-final-design.md`: a list of the 26 screens with their chip, state and issues, linking to each slide on the home page, then what was decided and the other pages. It does not repeat the frames.
- `harness-ideas.html`: the archive of the three layouts the final design was chosen from. Quiet, Workshop and Ledger show the same session from launch through refusal, approval, edit, subagents and completion; compare matching frames with A/B/C. The final design took Workshop's structured results and Ledger's way of opening an agent. These are static proposals, not captures. `scripts/pages/harness_ideas.py` renders `scripts/pages/harness-ideas.txt` with `scripts/term.py`; all layouts share the terminal palette in `assets/preview.css`.
- `decisions.html` (linked from Screens, not in the navigation): design mocks of how the harness asks its operator, all planned: the `ask` box (options with one focused, a typed answer, several choices), the permission box for a command outside the sandbox (exact command, folder, the agent's reason, what the step adds; once, for the session by prefix, or no), tool roots accepted once, auto mode running and then stopping at a box, and a child's labelled box with the agent rows under the status line. Drawn from the product's operator decisions RFC; the rows are `scripts/pages/decisions-scenes.txt`, built by `scripts/pages/harness.py`, and the box is tone `b` in `scripts/term.py`. It is a page of its own because `harness.html` is at its size limits; that page's slider shows one frame of each box, this page the variants. Results and refusals are drawn as in the final design.
- `assurance.html`: distinguish the proposed native checks from Core’s two-clone replay, receiver controls, proof and test boundaries. `#preview` identifies the Core release.
- `quickstart.html` (Core CLI): install the standalone CLI, optionally use Claude Code (`#claude`), then follow a real change to Harbor across two clones. The command boxes are highlights, not a script for an empty repository.
- `install.sh`: the installer, served as `https://writfold.dev/install.sh` (see "Releasing the installer").
- `404.html`: the missing-page response.

Old addresses (`how.html`, `how/*.html`, `status.html` and earlier stubs) were deleted on 3 December 2026 by the owner's decision, not redirected. The release log, roadmap, what runs today and the FAQ are not on the site: release notes are `docs/guide/changes.md`, what is built is the status column of `docs/guide/README.md`, and what is planned is the GitHub milestones. News is not a page either: the footer's News link goes to dated notes in the product repository (`docs/news/`), each saying what runs today and what is planned.

Describe only exercised capabilities as running. The [agent design](https://github.com/writfold-dev/writfold/issues/450) uses Core in every native session. Keep the [site preview](https://github.com/writfold-dev/writfold/issues/449) visibly distinct from the available CLI and link to the milestone tracker.

## Writing pages

`scripts/build_pages.py` writes static HTML from shared parts (head, header, footer, `page`, `copy_line`, the 404 page) and six page sources in `scripts/pages/`.

```sh
python3 scripts/build_pages.py
```

Edit a page's copy in `scripts/pages/<name>.py`, run the script, and review the HTML it writes. The committed HTML is still the publication input: packaging and publishing never run these scripts.

- Terminal frames are rows of tone letters for `scripts/term.py`. The slider is built once by `scripts/pages/screens.py` from `scripts/pages/harness-scenes.txt` and used by the home page; `assets/terminal.js` and `assets/preview.css` load there, and `assets/harness.css` holds the chips.
- To refresh the terminal mock, run `cargo run -q -p writfold-agent -- --demo --once` in the product repository's harness branch for the plain transcript, or `--demo` under `tmux new -d -x 100 -y 40` and `capture-pane -e -p` for the colours, and copy the text unchanged, one block per row with its tone letter. For real CLI examples, keep one command per box. No shell prompt, transcript, placeholder ID or receipt dump. Link to the full demonstration rather than squeezing it onto a page.
- The Harbor demo files and transcripts live under `scripts/examples/story/`, outside the publication package. To refresh them, run `sh scripts/examples/story-demo.sh DIR OUT` with the release `writfold`, `git` and `cargo` on PATH (DIR must not exist), then `python3 scripts/examples/story-trim.py OUT`. Review and copy `OUT/<beat>.site.txt`, `OUT/version.txt` and `OUT/checkpoint.md` into `scripts/examples/story/output/`.
- A command with a Copy button is written with `copy_line`. `assets/copy.js` shows the button only when the clipboard is usable; without JavaScript the command is plain selectable text.
- The release the site describes is `VERSION` and `RELEASED` at the top of `scripts/build_pages.py`, and `product_release` in `scripts/package.py`. A release sets `VERSION` and `RELEASED` and nothing else in the copy; `scripts/release site` in the product repository then stamps the installer pins, `product_release` and the social card. Page copy changes at a release only when a command shown on a page prints something different.

## Design mock or screenshot

Every slide wears a chip that says what the frame is. **Design mock** (dashed, copper) is a frame drawn from the decided design. **Screenshot** (solid, green) is a capture of the real app. The chip is separate from the built, partial or planned mark, which says how much of the screen the product has. Only a built or partly built screen may be a screenshot (the build refuses a planned one), and a page may only call a frame real when it was captured.

A screenshot is still crisp text, not a raster image: its rows are the real output, painted by the same frame.

1. In a worktree of the product repository, build with `nice -n 19 cargo build -p writfold-agent -j 2`, then run the screen under tmux at the slide's width: `tmux new -d -s shot -x 100 -y 40 'target/debug/writfold-agent --demo'`, drive it to the screen, and `tmux capture-pane -t shot -e -p`.
2. Convert the capture to rows: one block per row, with the tone letter that matches its colour (`scripts/term.py` lists them), the text unchanged. Replace that slide's rows in `scripts/pages/harness-scenes.txt`.
3. Flip the chip by appending ` | shot` to the slide's `## id | title | state | issues` line (after the optional width). Reverting it is deleting the token. Update the state and issues to match what is now built.
4. `python3 scripts/build_pages.py`, then `python3 scripts/check_site.py --check`. The home page and the Screens list count the screenshots by themselves.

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
- the six pages at 1440 and 360 pixels wide, in light and dark, with no horizontal overflow, including the command boxes and Copy buttons;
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

`install.sh` installs one release by default, named by three lines at its top: `WRITFOLD_DEFAULT_VERSION`, `WRITFOLD_DEFAULT_SHA256` and `WRITFOLD_DEFAULT_AGENT_SHA256` (the `writfold-agent` binary that `--agent` also installs). For that version each downloaded binary must match both the release's `.sha256` file and the checksum pinned in the script, so a swapped release asset is refused. Stamp all three lines at each release (`scripts/release site` in the product repository does it), after the release assets exist and their re-downloaded copies have passed `sha256sum -c` (a script published ahead of its release refuses to install):

```sh
v=0.5.0-dev.10                      # the new release, without the leading v
sha=$(cut -d' ' -f1 /path/to/downloaded/writfold-x86_64-linux-musl.sha256)
agent=$(cut -d' ' -f1 /path/to/downloaded/writfold-agent-x86_64-linux-musl.sha256)
sed -i -e "s/^WRITFOLD_DEFAULT_VERSION=.*/WRITFOLD_DEFAULT_VERSION=\"$v\"/" \
       -e "s/^WRITFOLD_DEFAULT_SHA256=.*/WRITFOLD_DEFAULT_SHA256=\"$sha\"/" \
       -e "s/^WRITFOLD_DEFAULT_AGENT_SHA256=.*/WRITFOLD_DEFAULT_AGENT_SHA256=\"$agent\"/" install.sh
git diff --stat install.sh          # expect exactly 3 lines changed
```

Then:

1. Set `VERSION` in `scripts/build_pages.py` to the same release and run it. It stops if `install.sh` pins a different version, so the manual steps on the page and the installer cannot disagree.
2. Run `bash scripts/test_install.sh` (offline: a fake release on a local server, an emptied environment, a fake `claude`, and `--agent` installing both binaries or neither).
3. Check `sh install.sh --dry-run` shows the new version, and `sh install.sh --no-plugin --prefix "$(mktemp -d)"` installs it and reports the new `writfold --version`.
4. Package and publish as below, then confirm `curl -s https://writfold.dev/install.sh | sha256sum` equals the digest of `_site/install.sh`.

## Social card

`scripts/mark.py` defines the pleated W with a copper corner. The home page and both header icons use the same folds. `python3 scripts/brand.py` (authoring only, Pillow 13 and DejaVu fonts) renders the SVGs, the 1200×630 social card and [`writfold-avatar.png`](writfold-avatar.png), a 1024px square for the GitHub organization. The avatar stays out of the site package. When changing the headline, update `ALT` in `scripts/build_pages.py`; run that script and repackage. The product's `scripts/release` independently checks the full dev suffix (including any patch number) before replacing it.

`scripts/diagrams.py` draws the linked chapter markers on the three supporting pages. The SVG is decorative; the text links and fold-out examples work without scripts. Test the markers and the open and closed examples on narrow screens too.

## Publish with GitHub Pages

1. Commit the static source, manifest, packaging script and workflow on `main`; `check_site.py --check` must report 0 problems.
2. The repository's Pages source is **GitHub Actions** and its custom domain is **writfold.dev**. `CNAME` alone does not configure Pages. Preserve the existing DNS and domain verification.
3. The `github-pages` environment is limited to `main`. The workflow checks that the full SHA is a commit on `main` and `package.py` refuses a site that fails its checks; that is the publication boundary.
4. Every push to `main` publishes that commit (owner decision, 18 December 2026: no manual step). **Publish static site** can also be run by hand from `main` with a full commit SHA to republish an earlier commit. The workflow checks commit ancestry and content hashes, packages those exact bytes, uploads and deploys. It does not build the product or generate documentation.
5. Check the deployment, HTTPS, apex and `www` behavior, root and anchor routes, a real missing URL, asset caching and external links. Record the site SHA and manifest with the Pages run. Keep the previous commit for rollback; dispatch its SHA to republish.

A website deployment does not release or qualify any Writfold build.

## Design

The wordmark uses Writfold's original folded-W icons. The train crossing the valley is a local 1350 × 758 AVIF. The site uses Latin subsets of Inter and JetBrains Mono served locally; the SIL Open Font License notices ship as `Inter-OFL.txt` and `JetBrainsMono-OFL.txt`.

Inside a terminal window the colours are the `--t-*` properties on `.window` in `assets/preview.css`: a Claude Code-like terminal palette (approximate values chosen here, no asset copied) on Alder's warm dark terminal ground, the same in the light and dark themes. The page around it keeps Alder's roles.

The light and dark colours in `assets/site.css` are paired roles from [Alder Linux's design tokens](https://github.com/alderlinux/alderlinux.github.io/blob/main/site/assets/tokens.css) (MIT). Paper, ink, green and copper follow `color-scheme` through `light-dark()`. When updating `--paper`, also update the theme-colour metadata in `scripts/build_pages.py` and `assets/theme.js`.

System follows the operating system's light or dark setting. The native Theme control offers System, Light and Paper Dark; `assets/theme.js` stores an explicit choice in local storage, and choosing System clears it. With JavaScript disabled the control stays hidden and the system theme still works. If storage is unavailable, the choice applies to the current page only.

Command boxes wrap on narrow screens. The visible command and the clipboard text must match exactly.

## License

The product and website code use the MIT license. `LICENSE.txt` is included in the published artifact.
