#!/usr/bin/env python3
"""Shorten the demo's captured output the way the site README allows.

    trim.py OUT            reads OUT/<page>.txt, writes OUT/<page>.site.txt

Only removals: run IDs, candidate IDs, digests and absolute paths become `…`, and lines
that repeat on every command are left out, each gap marked by one `…` line. Nothing is
reworded. What a page shows is cut from the .site.txt by hand; this does the mechanical part.
"""
import re
import sys
from pathlib import Path

DROP = [
    r"^# coverage=", r"^# note: written to ", r"^# note: plan research @", r"^# note: output tails",
    r"^# note: standing is derived", r"^# note: receipts of run", r"^# note: recorded ",
    r"^# note: no project ", r"^# note: mode commit-message:", r"^  field: ", r"^  done: recorded",
    r"^\[exit \d+\]$",
]
SUBS = [
    (r"run-\d{8}T\d{6}Z-[0-9a-f]{6}", "run-…"),
    (r"\b\d{8}T\d{6}Z-[0-9a-f]{6}\b", "…"),                       # receipts, candidates, statements
    (r"(/[\w.@-]+)+/home2?(?=/)", "~"),                           # the demo's home directories
    (r"(/[\w.@-]+)+/harbor\.git", "…/harbor.git"),
    (r"templates/[0-9a-f]{64}", "templates/…"),
    (r"⟦cite [^⟧]*⟧", "⟦cite …⟧"),
    (r"\b([0-9a-f]{12})[0-9a-f]{28}\b", r"\1…"),                  # full commit IDs
    (r"pin-(\d)-[0-9a-f]{8}", r"pin-\1-…"),
]

def trim(text):
    out, gap = [], False
    for line in text.splitlines():
        if any(re.search(rx, line) for rx in DROP):
            gap = True
            continue
        if line.startswith("$ ") and out and gap:
            out.append("…")
        elif gap and not line.startswith("$ "):
            out.append("…")
        gap = False
        for rx, to in SUBS:
            line = re.sub(rx, to, line)
        out.append(line)
    if gap:
        out.append("…")
    return "\n".join(out) + "\n"

if __name__ == "__main__":
    for path in sorted(Path(sys.argv[1]).glob("*.txt")):
        if path.name.endswith((".site.txt", ".plan.txt")):
            continue
        path.with_suffix("").with_suffix(".site.txt").write_text(trim(path.read_text(encoding="utf-8")), encoding="utf-8")
