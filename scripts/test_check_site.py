#!/usr/bin/env python3
"""Plant faults in a copy of the site and expect check_site.py and package.py to refuse.

    python3 scripts/test_check_site.py

Standard library only; offline. Each case copies the site to a fresh temporary
directory, plants one fault, and expects `check_site.py --check` to exit 1 naming it,
and `package.py` to refuse before it copies anything. A clean copy must pass both.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def copy(dest):
    shutil.copytree(ROOT, dest, ignore=shutil.ignore_patterns(".git", "_site", "__pycache__", "budget-report.json"))


def run(site, *argv):
    return subprocess.run([sys.executable, *argv], cwd=site, capture_output=True, text=True)


def oversized(site):
    page = site / "how-it-works.html"
    page.write_text(page.read_text(encoding="utf-8").replace("</main>", "<p>" + "padding " * 4000 + "</p></main>"), encoding="utf-8")
    return "how-it-works.html: raw"


def unlisted(site):
    (site / "assets" / "stray.txt").write_text("not in the allowlist\n", encoding="utf-8")
    return "assets/stray.txt: in assets/ but not in the allowlist"


def broken_anchor(site):
    page = site / "index.html"
    page.write_text(page.read_text(encoding="utf-8").replace("</main>", '<a href="/quickstart.html#nowhere">x</a></main>'), encoding="utf-8")
    return "quickstart.html has no id 'nowhere'"


def main():
    failed = 0
    with tempfile.TemporaryDirectory(prefix="check-site-") as scratch:
        clean = Path(scratch) / "clean"
        copy(clean)
        r = run(clean, "scripts/check_site.py", "--check")
        if r.returncode != 0:
            print(f"FAIL clean copy refused:\n{r.stdout[-800:]}{r.stderr}")
            failed += 1
        r = run(clean, "scripts/package.py", "--output", str(Path(scratch) / "clean-out"))
        if r.returncode != 0:
            print(f"FAIL clean copy not packaged:\n{r.stderr}")
            failed += 1
        for plant in (oversized, unlisted, broken_anchor):
            site = Path(scratch) / plant.__name__
            copy(site)
            expect = plant(site)
            r = run(site, "scripts/check_site.py", "--check")
            if r.returncode != 1 or expect not in r.stdout:
                print(f"FAIL {plant.__name__}: check_site did not refuse with {expect!r}")
                failed += 1
            out = Path(scratch) / f"{plant.__name__}-out"
            r = run(site, "scripts/package.py", "--output", str(out))
            if r.returncode == 0 or "Refused by scripts/check_site.py" not in r.stderr or expect not in r.stderr or out.exists():
                print(f"FAIL {plant.__name__}: package.py did not refuse before copying ({r.stderr.strip()[:200]!r})")
                failed += 1
            else:
                print(f"ok   {plant.__name__}: refused ({expect})")
    print("test_check_site: " + ("passed" if not failed else f"{failed} failed"))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
