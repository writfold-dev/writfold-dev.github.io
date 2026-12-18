#!/usr/bin/env python3
"""Package already-written static files; never fetch or render product docs."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent.parent
FILES = (
    ".nojekyll", "404.html", "CNAME", "LICENSE.txt", "index.html", "quickstart.html", "concepts.html", "harness.html", "harness-ideas.html", "decisions.html", "assurance.html",
    # The installer, served as https://writfold.dev/install.sh. GitHub Pages picks the
    # content type from the extension (application/x-sh); `curl … | sh` ignores it.
    "install.sh",
    "assets/copy.js", "assets/favicon.svg", "assets/og-image.png", "assets/site.css", "assets/theme.js",
    "assets/writfold-icon-dark.svg", "assets/writfold-icon.svg",
    "assets/preview.css", "assets/harness.css", "assets/harness-ideas.css", "assets/terminal.js", "assets/valley.avif",
    "assets/inter.woff2", "assets/mono.woff2", "Inter-OFL.txt", "JetBrainsMono-OFL.txt",
)
MANIFEST = ROOT / "content-manifest.json"


def digest(path):
    if path.is_symlink() or not path.is_file():
        raise SystemExit(f"Not a regular publication file: {path}")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh-manifest", action="store_true",
                        help="Locally approve updated bytes before review and commit")
    parser.add_argument("--output", type=Path, default=ROOT / "_site",
                        help="New artifact directory; existing destinations are never replaced")
    args = parser.parse_args()
    # The size budgets, links and anchors (scripts/check_site.py), before anything
    # is copied: the same refusal runs in `scripts/release site` and in pages.yml.
    import check_site
    report = check_site.measure()
    refused = check_site.over(report, check_site.budgets()) + check_site.problems(report)
    if refused:
        raise SystemExit("Refused by scripts/check_site.py:\n  " + "\n  ".join(refused))
    actual = {name: digest(ROOT / name) for name in FILES}
    if args.refresh_manifest:
        manifest = {
            "schema_version": 1,
            "canonical_origin": "https://writfold.dev",
            "product_release": "v0.6.0-dev.80",
            "product_source_commit": "1454842cb90f1bd5f303e44da19a43f147eb60c3",
            "product_source_visibility": "public",
            "files": actual,
        }
        MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if manifest.get("schema_version") != 1 or manifest.get("canonical_origin") != "https://writfold.dev":
        raise SystemExit("Unrecognized publication manifest")
    if manifest.get("files") != actual:
        raise SystemExit("Publication bytes differ from the approved content manifest")
    if (ROOT / "CNAME").read_text(encoding="utf-8") != "writfold.dev\n":
        raise SystemExit("Unexpected custom domain")
    destination = args.output.absolute()
    if destination.exists() or destination.is_symlink():
        raise SystemExit("Artifact directory already exists; select a new --output")
    destination.mkdir()
    for name in FILES:
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, target)
    shutil.copyfile(MANIFEST, destination / MANIFEST.name)
    print(f"Packaged manifest-matched static files into {destination}/")


if __name__ == "__main__":
    main()
