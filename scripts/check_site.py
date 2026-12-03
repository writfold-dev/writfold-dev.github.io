#!/usr/bin/env python3
"""Measure the published site against its budgets, offline.

    check_site.py --report     print the table and write budget-report.json
    check_site.py --baseline   the same, written to budget-baseline.json
    check_site.py --check      refuse (exit 1) on any problem listed below the table

A problem is a total or a page over its limit in budgets.json (unless an exception row
there gives the file or total, the measure, a higher limit and a reason), a broken
internal link or anchor, a duplicate ID, a load from another origin, and a file in assets/ that is unlisted or unreferenced.
scripts/package.py runs --check before it copies anything.

Reads the allowlist (FILES in scripts/package.py) and the limits in budgets.json.
Standard library only; fetches nothing; two runs on the same tree give the same bytes.
"""
import argparse
import gzip
import json
import re
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from package import FILES  # noqa: E402

CAPTURE = ("scripts/examples/", "scripts/frames/")   # capture tooling, listed apart
CHECKER = ("scripts/check_site.py", "scripts/test_check_site.py")


def gz(data):
    return len(gzip.compress(data, 9, mtime=0))


class Page(HTMLParser):
    """Visible words inside <main>, leaving out <pre>, <script> and <style>;
    and the local resources the page loads."""
    SKIP = {"pre", "script", "style"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.main = self.skip = 0
        self.words = 0
        self.loads = []          # (kind, href)
        self.links = []          # every href and src
        self.ids = []
        self.refresh = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            self.ids.append(a["id"])
        self.links += [a[k] for k in ("href", "src") if a.get(k)]
        if a.get("srcset"):
            self.links.append(a["srcset"].split()[0])
        if tag == "meta" and a.get("property") == "og:image":
            self.links.append(a.get("content") or "")
        if tag == "main":
            self.main += 1
        if tag in self.SKIP:
            self.skip += 1
        if tag == "meta" and (a.get("http-equiv") or "").lower() == "refresh":
            self.refresh = (a.get("content") or "").split("url=", 1)[-1]
        if tag == "link" and a.get("href"):
            rel = (a.get("rel") or "").split()
            if "stylesheet" in rel or "icon" in rel or "preload" in rel:
                self.loads.append(("preload" if "preload" in rel else rel[0], a["href"]))
        if tag == "script" and a.get("src"):
            self.loads.append(("script", a["src"]))
        if tag == "img" and a.get("src"):
            self.loads.append(("img", a["src"]))
        if tag == "source" and a.get("srcset"):
            self.loads.append(("img", a["srcset"].split()[0]))

    def handle_endtag(self, tag):
        if tag == "main":
            self.main -= 1
        if tag in self.SKIP:
            self.skip -= 1

    def handle_data(self, data):
        if self.main and not self.skip:
            self.words += len(re.findall(r"[\w’'&;.-]*\w[\w’'&;.-]*", data))


def parse(path):
    p = Page()
    p.feed(path.read_text(encoding="utf-8"))
    return p


def local(href):
    """The allowlisted file a same-origin URL names, or None."""
    if re.match(r"^[a-z]+:|^//", href):
        return None
    name = href.split("#")[0].split("?")[0].lstrip("/")
    return name or "index.html"


def css_fonts(css):
    return sorted({m.lstrip("/") for m in re.findall(r"url\(['\"]?([^)'\"]+\.woff2)", css)})


def kind(name, parsed):
    if name.endswith(".html"):
        if name == "404.html":
            return "404"
        return "stub" if parsed[name].refresh is not None else "page"
    if name.endswith(".css"):
        return "css"
    if name.endswith(".js"):
        return "js"
    if name.endswith(".woff2"):
        return "font"
    if name == "assets/og-image.png":
        return "social"
    if name == "install.sh":
        return "installer"
    return "other"


def source_bytes():
    rows = {}
    for path in sorted((ROOT / "scripts").rglob("*")):
        rel = path.relative_to(ROOT).as_posix()
        if not path.is_file() or "__pycache__" in rel:
            continue
        if rel.startswith(CAPTURE):
            group = "capture"
        elif rel in CHECKER:
            group = "checker"
        elif rel.endswith(".py") and "/" not in rel[len("scripts/"):] or rel.startswith("scripts/pages/"):
            group = "generator"
        else:
            group = "other"
        rows[rel] = (group, path.stat().st_size)
    return rows


def cold(name, parsed, data):
    """Gzip bytes a cold visit to page `name` fetches: the page and every local resource it
    loads, fonts included when the page preloads one or draws a terminal frame."""
    files = [name]
    for _, href in parsed[name].loads:
        f = local(href)
        if f and f in data and f not in files:
            files.append(f)
    html = data[name].decode("utf-8")
    if 'class="term-frame' in html or any(k == "preload" for k, _ in parsed[name].loads):
        for f in files[:]:
            if f.endswith(".css"):
                files += [x for x in css_fonts(data[f].decode("utf-8")) if x in data and x not in files]
    return files, sum(gz(data[f]) for f in files)


def commit():
    try:
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "--", *FILES], cwd=ROOT,
                               capture_output=True, text=True, check=True).stdout.strip()
        return head + ("+dirty" if dirty else "")
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def measure():
    data = {name: (ROOT / name).read_bytes() for name in FILES}
    parsed = {n: parse(ROOT / n) for n in FILES if n.endswith(".html")}
    files = {}
    for name in FILES:
        row = {"kind": kind(name, parsed), "raw": len(data[name]), "gzip": gz(data[name])}
        if row["kind"] == "page":
            row["words"] = parsed[name].words
        if row["kind"] == "stub":
            row["to"] = parsed[name].refresh
        files[name] = row
    total = lambda k, f="raw": sum(r[f] for r in files.values() if r["kind"] == k)
    home_files, home_cold = cold("index.html", parsed, data)
    src = source_bytes()
    totals = {
        "pages": sum(1 for r in files.values() if r["kind"] == "page"),
        "page_raw": total("page"),
        "words": total("page", "words"),
        "css_raw": total("css"),
        "js_raw": total("js"),
        "fonts_raw": total("font"),
        "social_raw": total("social"),
        "installer_raw": total("installer"),
        "allowlist_files": len(files),
        "allowlist_raw": sum(r["raw"] for r in files.values()),
        "home_cold_gzip": home_cold,
        "home_cold_files": home_files,
        "generator": sum(b for g, b in src.values() if g == "generator"),
        "capture_tooling": sum(b for g, b in src.values() if g == "capture"),
        "checker": sum(b for g, b in src.values() if g == "checker"),
    }
    return {"schema": "writfold-site-budget/1", "site_commit": commit(), "totals": totals,
            "files": files, "sources": {k: {"group": g, "raw": b} for k, (g, b) in src.items()}}


SITE_ORIGIN = "https://writfold.dev/"


def target(page, href):
    """(file, fragment) for a same-site link, or None for another site."""
    if href.startswith(SITE_ORIGIN):
        href = "/" + href[len(SITE_ORIGIN):]
    if re.match(r"^[a-z]+:|^//", href):
        return None
    path, _, frag = href.partition("#")
    path = path.split("?")[0]
    if not path:
        name = page
    elif path.startswith("/"):
        name = path.lstrip("/")
    else:
        name = (Path(page).parent / path).as_posix()
    if name == "" or name.endswith("/"):
        name += "index.html"
    return name, frag


def problems(report):
    data = {n: (ROOT / n) for n in FILES}
    parsed = {n: parse(data[n]) for n in FILES if n.endswith(".html")}
    css = {n: data[n].read_text(encoding="utf-8") for n in FILES if n.endswith(".css")}
    found, used = [], set()
    for name, p in parsed.items():
        dup = sorted({i for i in p.ids if p.ids.count(i) > 1})
        if dup:
            found.append(f"{name}: duplicate id {', '.join(dup)}")
        for kind_, href in p.loads:
            if re.match(r"^[a-z]+:|^//", href):
                found.append(f"{name}: loads {href} from another origin")
        for href in p.links:
            t = target(name, href)
            if t is None:
                continue
            f, frag = t
            used.add(f)
            if f not in data:
                found.append(f"{name}: link {href} names no published file")
            elif frag and f.endswith(".html") and frag not in parsed[f].ids:
                found.append(f"{name}: link {href}: {f} has no id {frag!r}")
    for name, text in css.items():
        for url in re.findall(r"url\(['\"]?([^)'\"]+)", text):
            if not url.startswith("data:"):
                used.add(target(name, url)[0] if target(name, url) else url)
    for path in sorted((ROOT / "assets").iterdir()):
        rel = path.relative_to(ROOT).as_posix()
        if rel not in data:
            found.append(f"{rel}: in assets/ but not in the allowlist")
    for name in FILES:
        if name.startswith("assets/") and name not in used:
            found.append(f"{name}: listed but no page or stylesheet references it")
    return found


def over(report, limits):
    """Every total and page over its budget, after the reasoned exceptions."""
    allowed = {}
    for row in limits.get("exceptions", []):
        if not str(row.get("reason", "")).strip():
            return [f"budgets.json: the exception for {row.get('file')} gives no reason"]
        allowed[(row["file"], row.get("measure", "raw"))] = row["limit"]
    found = []
    for key, limit in limits.get("totals", {}).items():
        limit = allowed.get(("totals", key), limit)
        if report["totals"][key] > limit:
            found.append(f"total {key} is {report['totals'][key]}, over its budget of {limit}")
    for name, lims in limits.get("pages", {}).items():
        r = report["files"].get(name)
        if r is None or r["kind"] != "page":
            found.append(f"{name}: budgeted but not a published page")
            continue
        for measure, limit in lims.items():
            limit = allowed.get((name, measure), limit)
            if r[measure] > limit:
                found.append(f"{name}: {measure} {r[measure]}, over its budget of {limit}")
    for name, r in report["files"].items():
        if r["kind"] == "page" and name not in limits.get("pages", {}):
            found.append(f"{name}: a substantive page with no budget")
    return found


def budgets():
    path = ROOT / "budgets.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def table(report, limits):
    t = report["totals"]
    out = [f"site commit {report['site_commit']}", "",
           f"{'file':34} {'kind':9} {'raw':>8} {'gzip':>7} {'words':>6}"]
    for name, r in report["files"].items():
        extra = r.get("words", r.get("to", ""))
        out.append(f"{name:34} {r['kind']:9} {r['raw']:>8} {r['gzip']:>7} {extra!s:>6}")
    out += ["", f"{'total':34} {'today':>10} {'budget':>10}"]
    for key in ("pages", "page_raw", "words", "css_raw", "js_raw", "fonts_raw",
                "social_raw", "installer_raw", "allowlist_files", "allowlist_raw", "home_cold_gzip",
                "generator", "capture_tooling", "checker"):
        limit = limits.get("totals", {}).get(key, "")
        flag = "  over" if isinstance(limit, int) and t[key] > limit else ""
        out.append(f"{key:34} {t[key]:>10} {limit!s:>10}{flag}")
    for name, lim in limits.get("pages", {}).items():
        r = report["files"].get(name)
        if r and r["kind"] == "page":
            for f in ("raw", "words"):
                flag = "  over" if r[f] > lim[f] else ""
                out.append(f"{name + ' ' + f:34} {r[f]:>10} {lim[f]:>10}{flag}")
    out.append(f"home cold files: {', '.join(t['home_cold_files'])}")
    return "\n".join(out)


def write(report, path):
    path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--report", action="store_true", help="print the table and write budget-report.json")
    ap.add_argument("--baseline", action="store_true", help="write budget-baseline.json instead")
    ap.add_argument("--check", action="store_true", help="exit 1 when anything is refused")
    args = ap.parse_args()
    report = measure()
    limits = budgets()
    report["problems"] = over(report, limits) + problems(report)
    print(table(report, limits))
    print("\n".join(["", f"problems: {len(report['problems'])}"] + ["  " + x for x in report["problems"]]))
    if args.report or args.baseline:
        write(report, ROOT / ("budget-baseline.json" if args.baseline else "budget-report.json"))
    if args.check and report["problems"]:
        sys.exit(f"check_site: {len(report['problems'])} problem(s); refused")


if __name__ == "__main__":
    main()
