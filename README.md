# Writfold website

The introduction to Writfold at **writfold.dev**. Static HTML, CSS and local scripts for theme selection and copying commands. No third-party requests, analytics, dependency installation or product build. The source files are the publication input. The folded-W assets are unchanged copies of Writfold's brand files.

## Pages

Three pages and the installer. The site is a short introduction; the product's guides (`docs/guide/*.md` in the Writfold repository, read on GitHub) are the documentation, and the pages link to them instead of restating them.

- `index.html` (Home): what Writfold is, the install command, one real screenshot of the agent and three short facts. Source: `scripts/pages/home.py` and `scripts/pages/shot.ansi`.
- `quickstart.html` (Get started): install, start the agent (`writfold`, then `/login`; `writfold-agent --demo` to try it without a key), the CLI on its own, and a real change to Harbor across two clones. The command boxes are highlights, not a script for an empty repository.
- `how-it-works.html`: rules in files, a refusal that says what to do, receipts that go stale, and what is proved, model-checked and tested.
- `install.sh`: the installer, served as `https://writfold.dev/install.sh` (see "Releasing the installer").
- `404.html`: the missing-page response.

Navigation: Get started, How it works, Docs and GitHub (both external). Old addresses (`concepts.html`, `harness.html`, `harness-ideas.html`, `decisions.html`, `assurance.html` and earlier) are deleted, not redirected. Release notes are `docs/guide/changes.md`; news is dated notes in `docs/news/` in the product repository.

Describe only what runs today. If something is not built, leave it off the site rather than caveat it. Check the status column of `docs/guide/README.md` and the release's `changes.md` first.

## Writing pages

`scripts/build_pages.py` writes static HTML from shared parts (head, header, footer, `page`, `copy_line`, the 404 page) and the page sources in `scripts/pages/`.

```sh
python3 scripts/build_pages.py
```

Edit a page's copy in `scripts/pages/<name>.py`, run the script, and review the HTML it writes. The committed HTML is the publication input: packaging and publishing never run these scripts.

- A command with a Copy button is written with `copy_line`. `assets/copy.js` shows the button only when the clipboard is usable; without JavaScript the command is plain selectable text. One command per box, no prompt, no output.
- The Harbor demo files and transcripts live under `scripts/examples/story/`, outside the publication package. To refresh them, run `sh scripts/examples/story-demo.sh DIR OUT` with the release `writfold`, `git` and `cargo` on PATH (DIR must not exist), then `python3 scripts/examples/story-trim.py OUT`. Review and copy `OUT/<beat>.site.txt`, `OUT/version.txt` and `OUT/checkpoint.md` into `scripts/examples/story/output/`.
- The release the site describes is `VERSION` and `RELEASED` at the top of `scripts/build_pages.py`, and `product_release` in `scripts/package.py`. A release sets those and nothing else in the copy; `scripts/release site` in the product repository stamps the installer pins, `product_release` and the social card.

## Refreshing the screenshot

The home page shows one frame captured from `writfold-agent --demo`. It is crisp text, not an image: the rows are the real output, painted by `scripts/term.py`.

1. With the released `writfold-agent`, a temporary `HOME` and temporary XDG folders (`env -i`, so nothing of yours is in the picture), run `tmux new -d -s shot -x 120 -y 28 'writfold-agent --demo'`. The demo plays on its own: poll `tmux capture-pane -t shot -e -p` until the text you want appears.
2. Save that output, unchanged, as `scripts/pages/shot.ansi`. `scripts/term.py` reads the colour codes and stops at a colour it does not know.
3. `python3 scripts/build_pages.py`, then `python3 scripts/check_site.py --check`. A character the fonts lack shows in a fallback face: add it to `scripts/fonts.py`.

Only use a real capture. Detailed design mocks live in the product repository's wiki, not here.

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
- the three pages at 1920, 1440, 768 and 390 pixels wide, in light and dark, with no horizontal overflow, including the command boxes and Copy buttons;
- the System, Light and Paper Dark theme choices, disabled JavaScript, 200% text zoom, and the keyboard skip link and focus;
- the packaged artifact in `_site/`, not only the working tree.

These are website checks, not product qualification.

## Size budgets

`scripts/check_site.py` measures the published files (the allowlist in `scripts/package.py`) offline, with the standard library only:

```sh
python3 scripts/check_site.py --report    # prints the table, writes budget-report.json (not committed)
```

Per file it gives raw and gzip bytes (`gzip -9`, no timestamp) and, for each substantive page, the words visible inside `<main>` with `<pre>`, `<script>` and `<style>` left out. Totals: pages, page bytes, words, CSS, JS, fonts, the social image, the installer, the whole allowlist, the cold home visit (the gzip sum of `index.html` and every local file it loads, the social image left out) and the generator (`scripts/*.py` and page sources; capture tooling under `scripts/examples/` and `scripts/frames/` and the checker itself are listed apart). The limits are in `budgets.json`. `budget-baseline.json` is an old report, kept for comparison. The limits are soft: raise them in `budgets.json` when the site honestly needs more.

`--check` refuses (exit 1): a total or a page over its limit, a substantive page with no budget, a broken internal link or anchor, a duplicate ID, a load from another origin, and a file in `assets/` that is unlisted or that nothing references. An exception is a row in `budgets.json` under `exceptions`: `{"file": "concepts.html" or "totals", "measure": "raw", "limit": N, "reason": "…"}`; a row without a reason is itself refused. `scripts/package.py` runs the same check before it copies anything, so `scripts/release site` and the `pages.yml` workflow refuse alike. `python3 scripts/test_check_site.py` plants an oversized page, an unlisted asset and a broken anchor in copies of the site and expects both the check and `package.py` to refuse each.

## Releasing the installer

`install.sh` installs one release by default, named by seven lines at its top: `WRITFOLD_DEFAULT_VERSION`, `WRITFOLD_DEFAULT_SHA256`, `WRITFOLD_DEFAULT_AGENT_SHA256` (`writfold-agent`, part of every install unless `--core`) and `WRITFOLD_DEFAULT_CRAWL_SHA256` (`writfold-crawl`, installed with `--crawl`), with the length of each file in bytes in `WRITFOLD_DEFAULT_SIZE`, `WRITFOLD_DEFAULT_AGENT_SIZE` and `WRITFOLD_DEFAULT_CRAWL_SIZE` (shown in the plan, checked after the download, and the space for them is checked first). For that version each downloaded binary must match both the release's `.sha256` file and the checksum pinned in the script, so a swapped release asset is refused. Stamp all seven lines at each release (`scripts/release site` in the product repository does it), after the release assets exist and their re-downloaded copies have passed `sha256sum -c` (a script published ahead of its release refuses to install):

```sh
v=0.5.0-dev.10                      # the new release, without the leading v
sha=$(cut -d' ' -f1 /path/to/downloaded/writfold-x86_64-linux-musl.sha256)
agent=$(cut -d' ' -f1 /path/to/downloaded/writfold-agent-x86_64-linux-musl.sha256)
crawl=$(cut -d' ' -f1 /path/to/downloaded/writfold-crawl-x86_64-linux-musl.sha256)
size=$(stat -c %s /path/to/downloaded/writfold-x86_64-linux-musl)
agent_size=$(stat -c %s /path/to/downloaded/writfold-agent-x86_64-linux-musl)
crawl_size=$(stat -c %s /path/to/downloaded/writfold-crawl-x86_64-linux-musl)
sed -i -e "s/^WRITFOLD_DEFAULT_VERSION=.*/WRITFOLD_DEFAULT_VERSION=\"$v\"/" \
       -e "s/^WRITFOLD_DEFAULT_SHA256=.*/WRITFOLD_DEFAULT_SHA256=\"$sha\"/" \
       -e "s/^WRITFOLD_DEFAULT_AGENT_SHA256=.*/WRITFOLD_DEFAULT_AGENT_SHA256=\"$agent\"/" \
       -e "s/^WRITFOLD_DEFAULT_CRAWL_SHA256=.*/WRITFOLD_DEFAULT_CRAWL_SHA256=\"$crawl\"/" \
       -e "s/^WRITFOLD_DEFAULT_SIZE=.*/WRITFOLD_DEFAULT_SIZE=\"$size\"/" \
       -e "s/^WRITFOLD_DEFAULT_AGENT_SIZE=.*/WRITFOLD_DEFAULT_AGENT_SIZE=\"$agent_size\"/" \
       -e "s/^WRITFOLD_DEFAULT_CRAWL_SIZE=.*/WRITFOLD_DEFAULT_CRAWL_SIZE=\"$crawl_size\"/" install.sh
git diff --stat install.sh          # expect exactly 7 lines changed
```

Then:

1. Set `VERSION` in `scripts/build_pages.py` to the same release and run it. It stops if `install.sh` pins a different version, so the manual steps on the page and the installer cannot disagree.
2. Run `bash scripts/test_install.sh` (offline: a fake release on a loopback server, an emptied environment, a fake `claude`; the screens are compared with `scripts/install_tests/expected/`, and `UPDATE_EXPECTED=1` rewrites them after a change that is meant).
3. Check `sh install.sh --dry-run` shows the new version, and `sh install.sh --no-plugin --prefix "$(mktemp -d)"` installs it and reports the new `writfold --version`.
4. Once the release is published, `bash scripts/rehearse_install.sh` runs `install.sh` against it in throwaway homes: fresh, already current, updates from the release before, `--core` and `--agent` (about a minute; it needs the network, unlike `test_install.sh`).
5. Package and publish as below, then confirm `curl -s https://writfold.dev/install.sh | sha256sum` equals the digest of `_site/install.sh`.

## Social card

`scripts/mark.py` defines the pleated W with a copper corner. The home page and both header icons use the same folds. `python3 scripts/brand.py` (authoring only, Pillow 13 and DejaVu fonts) renders the SVGs, the 1200×630 social card and [`writfold-avatar.png`](writfold-avatar.png), a 1024px square for the GitHub organization. The avatar stays out of the site package. When changing the headline, update `ALT` in `scripts/build_pages.py`; run that script and repackage. The product's `scripts/release` independently checks the full dev suffix (including any patch number) before replacing it.

`scripts/diagrams.py` draws the linked chapter markers on the two content pages. The SVG is decorative; the text links and fold-out examples work without scripts. Test the markers and the open and closed examples on narrow screens too.

## Publish with GitHub Pages

1. Commit the static source, manifest, packaging script and workflow on `main`; `check_site.py --check` must report 0 problems.
2. The repository's Pages source is **GitHub Actions** and its custom domain is **writfold.dev**. `CNAME` alone does not configure Pages. Preserve the existing DNS and domain verification.
3. The `github-pages` environment is limited to `main`. The workflow checks that the full SHA is a commit on `main` and `package.py` refuses a site that fails its checks; that is the publication boundary.
4. Every push to `main` publishes that commit (owner decision, 18 December 2026: no manual step). **Publish static site** can also be run by hand from `main` with a full commit SHA to republish an earlier commit. The workflow checks commit ancestry and content hashes, packages those exact bytes, uploads and deploys. It does not build the product or generate documentation.
5. Check the deployment, HTTPS, apex and `www` behavior, root and anchor routes, a real missing URL, asset caching and external links. Record the site SHA and manifest with the Pages run. Keep the previous commit for rollback; dispatch its SHA to republish.

A website deployment does not release or qualify any Writfold build.

## Design

The wordmark uses Writfold's original folded-W icons. The train crossing the valley is a local 1296 × 680 AVIF.

Headings are set in Besley, a Clarendon like the ones on railway timetables and park signs. Text is Libre Franklin; commands and the terminal are JetBrains Mono. `assets/signs.woff2` holds a few terminal signs drawn for this site. `scripts/fonts.py` (authoring only, needs fontTools and brotli) cuts all four from the upstream files; run it again when a page needs a new character. The SIL Open Font License notices ship as `Besley-OFL.txt`, `LibreFranklin-OFL.txt` and `JetBrainsMono-OFL.txt`. The `*-fallback` faces in `assets/site.css` give system fonts the same width and height, so the page does not move when the fonts load; measure them again if a font changes.

The type scale is the `--s*` properties in `assets/site.css`. Every block ends on the right edge of `.wrap`.

Inside a terminal window the colours are the `--t-*` properties on `.window` in `assets/site.css`: a Claude Code-like terminal palette (approximate values chosen here, no asset copied) on Alder's warm dark terminal ground, the same in the light and dark themes. The page around it keeps Alder's roles.

The light and dark colours in `assets/site.css` are paired roles from [Alder Linux's design tokens](https://github.com/alderlinux/alderlinux.github.io/blob/main/site/assets/tokens.css) (MIT). Paper, ink, green and copper follow `color-scheme` through `light-dark()`. When updating `--paper`, also update the theme-colour metadata in `scripts/build_pages.py` and `assets/theme.js`.

System follows the operating system's light or dark setting. The native Theme control offers System, Light and Paper Dark; `assets/theme.js` stores an explicit choice in local storage, and choosing System clears it. With JavaScript disabled the control stays hidden and the system theme still works. If storage is unavailable, the choice applies to the current page only.

A command keeps one line at every width: the type gets smaller, then the box scrolls. Only commands over 80 characters wrap, and only between words. The visible command and the clipboard text must match exactly.

## License

The product and website code use the MIT license. `LICENSE.txt` is included in the published artifact.
