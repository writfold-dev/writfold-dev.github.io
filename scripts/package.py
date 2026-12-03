#!/usr/bin/env python3
"""Package already-written static files; never fetch or render product docs."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent.parent
FILES = (
    ".nojekyll", "404.html", "CNAME", "LICENSE.txt", "index.html", "quickstart.html", "concepts.html", "assurance.html", "how.html", "status.html",
    # Redirect stubs for the ten How it works pages (scripts/build_pages.py, STUBS).
    "how/gates.html", "how/plans.html", "how/policy.html", "how/skills.html", "how/guards.html",
    "how/delivery.html", "how/ladder.html", "how/sessions.html", "how/stores.html", "how/checkpoints.html",
    # Redirect stubs for addresses that were published earlier; they carry no content.
    "earlier.html", "docs.html", "glossary.html", "tuft.html", "weft.html", "splicery.html",
    # The installer, served as https://writfold.dev/install.sh. GitHub Pages picks the
    # content type from the extension (application/x-sh); `curl … | sh` ignores it.
    "install.sh",
    "assets/copy.js", "assets/favicon.svg", "assets/og-image.png", "assets/site.css", "assets/theme.js",
    # The terminal-capture font (scripts/build_term_font.py) and the licence it ships under.
    "assets/term-Regular.woff2", "assets/term-Bold.woff2", "assets/term-LICENSE.txt",
    "assets/writfold-icon-dark.svg", "assets/writfold-icon.svg",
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
    actual = {name: digest(ROOT / name) for name in FILES}
    if args.refresh_manifest:
        manifest = {
            "schema_version": 1,
            "canonical_origin": "https://writfold.dev",
            "product_release": "v0.6.0-dev.62",
            "product_source_commit": "5f621403a4f57963fef939b43deb99a2c5189bb7",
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
