"""Inline SVG diagrams for How it works, drawn with the site's .fd classes so they
follow the theme. Each has a wide drawing and a stacked one for narrow screens.
They are drawings of how the product decides, not captured output."""


def _arrow(x1, y1, x2, y2, read=False):
    cls = "fd-arrow fd-arrow-read" if read else "fd-arrow"
    return f'<path class="{cls}" d="M{x1} {y1} L{x2} {y2}" marker-end="url(#MARKER)"/>'


def _defs(marker):
    return (f'<defs><marker id="{marker}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
            'markerHeight="7" orient="auto-start-reverse"><path class="fd-head" d="M0 0 L10 5 L0 10 z"/></marker></defs>')


def _box(x, y, w, h, title, lines=(), cls="fd-box", note_cls="fd-note"):
    out = [f'<rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="8"/>',
           f'<text class="fd-item" x="{x + 14}" y="{y + 24}">{title}</text>']
    for n, (text, c) in enumerate(lines):
        out.append(f'<text class="{c or note_cls}" x="{x + 14}" y="{y + 46 + n * 19}">{text}</text>')
    return "".join(out)


def _svg(name, cls, w, h, label, body):
    marker = f"fd-head-{name}-{cls}"
    return (f'<svg class="fd {cls}" viewBox="0 0 {w} {h}" role="img" aria-label="{label}">'
            f'{_defs(marker)}{body.replace("MARKER", marker)}</svg>')


SESSIONS_LABEL = ("Two agent sessions in one clone of harbor, each reading its own current run from the "
                  "clone's local pointers: its session's pointer first, then its work tree's, then the clone's "
                  "shared one. Drawn from the demo's pointers.")


def sessions():
    wide = "".join([
        _box(16, 30, 214, 74, "Session A", [("in ~/src/harbor", None)]),
        _box(16, 176, 214, 74, "Session B", [("in ~/src/harbor", None)]),
        _box(296, 16, 300, 248, "The clone&#8217;s local pointers", [
            ("1  session A → ledger run", "fd-cmd"),
            ("1  session B → signing-key run", "fd-cmd"),
            ("", None),
            ("2  work tree   (not set)", "fd-cmd"),
            ("3  shared    → ledger run", "fd-cmd"),
            ("", None),
            ("the most specific pointer", "fd-note"),
            ("that is set decides", "fd-note"),
        ], cls="fd-kb"),
        _box(660, 30, 204, 74, "Batch ledger writes", [("its gates are met", None)]),
        _box(660, 176, 204, 74, "Rotate the signing key", [("no plan: owes every gate", None)]),
        _arrow(230, 67, 294, 60, read=True), _arrow(598, 60, 658, 67, read=True),
        _arrow(230, 213, 294, 85, read=True), _arrow(598, 85, 658, 213, read=True),
        '<text class="fd-read" x="16" y="292">A&#8217;s git commit is judged against its own run, whatever B starts.</text>',
    ])
    tall = "".join([
        _box(10, 10, 190, 64, "Session A", [("in ~/src/harbor", None)]),
        _box(220, 10, 190, 64, "Session B", [("in ~/src/harbor", None)]),
        _box(10, 104, 400, 196, "The clone&#8217;s local pointers", [], cls="fd-kb"),
        '<text class="fd-cmd" x="24" y="150">1 session A → ledger run</text>',
        '<text class="fd-cmd" x="24" y="169">1 session B → signing-key run</text>',
        '<text class="fd-cmd" x="24" y="188">2 work tree (not set)</text>',
        '<text class="fd-cmd" x="24" y="207">3 shared → ledger run</text>',
        '<text class="fd-note" x="24" y="238">The most specific pointer that is set</text>',
        '<text class="fd-note" x="24" y="257">decides, even when its run is closed.</text>',
        '<text class="fd-read" x="24" y="282">Proved in Lean.</text>',
        _box(10, 330, 190, 64, "Ledger run", [("gates met", None)]),
        _box(220, 330, 190, 64, "Signing-key run", [("owes every gate", None)]),
        _arrow(105, 76, 105, 102, read=True), _arrow(315, 76, 315, 102, read=True),
        _arrow(105, 302, 105, 328, read=True), _arrow(315, 302, 315, 328, read=True),
    ])
    return (_svg("sessions", "fd-wide", 880, 304, SESSIONS_LABEL, wide)
            + _svg("sessions", "fd-tall", 420, 404, SESSIONS_LABEL, tall))


STORE_LABEL = ("A decision in the knowledge base, or a run recording its artifacts, cites a reproducer in an attached store at the commit where it "
               "was written. The store was tidied later and the file moved; the citation is still judged at its "
               "pinned commit, so it stays fresh. The store's declaration says where every machine finds the clone.")


def store():
    wide = "".join([
        _box(16, 20, 300, 112, "A decision, or a run&#8217;s artifact", [
            ("cites repo=scratch rev=a1b2…", "fd-cmd"),
            ("path=work/fuzz/repro.py blob=…", "fd-cmd"),
            ("in the KB, tracked", None),
        ], cls="fd-kb"),
        _box(16, 168, 300, 112, ".writfold/stores/scratch.toml", [
            ("url = git@host:me/scratch.git", "fd-cmd"),
            ("role = attached (pinned)", "fd-cmd"),
            ("committed once, read on every machine", None),
        ]),
        _box(392, 20, 472, 260, "scratch: an attached store", [], cls="fd-box"),
        _box(412, 60, 432, 74, "commit a1b2", [("work/fuzz/repro.py  ← the cited bytes", "fd-cmd")], cls="fd-new-box"),
        _box(412, 156, 432, 74, "head, tidied later", [("archive/fuzz/repro.py  (moved)", "fd-cmd")]),
        '<text class="fd-read" x="412" y="262">judged at a1b2: fresh. The head is never read.</text>',
        _arrow(318, 76, 410, 97, read=True),
        _arrow(318, 224, 390, 224),
        '<text class="fd-note" x="16" y="312">Each machine finds the clone: its own map, then a search root or path hint whose origin is the declared URL.</text>',
    ])
    tall = "".join([
        _box(10, 10, 400, 100, "A decision, or a run&#8217;s artifact", [
            ("cites repo=scratch rev=a1b2…", "fd-cmd"),
            ("path=work/fuzz/repro.py", "fd-cmd"),
        ], cls="fd-kb"),
        _box(10, 140, 400, 210, "scratch: an attached store", []),
        _box(26, 178, 368, 70, "commit a1b2", [("work/fuzz/repro.py", "fd-cmd")], cls="fd-new-box"),
        _box(26, 262, 368, 70, "head, tidied later", [("archive/fuzz/repro.py", "fd-cmd")]),
        _arrow(210, 112, 210, 176, read=True),
        '<text class="fd-read" x="10" y="378">Judged at a1b2: fresh.</text>',
        _box(10, 396, 400, 82, ".writfold/stores/scratch.toml", [("url, role = attached (pinned)", "fd-cmd")]),
    ])
    return (_svg("store", "fd-wide", 880, 324, STORE_LABEL, wide)
            + _svg("store", "fd-tall", 420, 488, STORE_LABEL, tall))


LADDER_LABEL = ("The ontology ladder: four rungs, each built on the one below. A taxonomy of kinds, an ontology "
                "of relations and lifecycles, a knowledge base of records that are instances of both, and "
                "guardrails that hold all three. Each rung is declared in files, flags the records that do not "
                "fit when it reads, and refuses the writes that would not fit.")

_RUNGS = [
    ("4  Guardrails", "gates/*.toml, [needs]", "a receipt that went stale", "status --set, gated edge"),
    ("3  Knowledge base", "inventory/: records, links", "find --where, vocab check", "record asset | link"),
    ("2  Ontology", "relations/, lifecycles/", "vocab check, kb context", "record link, status --set"),
    ("1  Taxonomy", "kinds/: is_a, required", "vocab check, kb context", "record asset"),
]


def ladder():
    wide = ['<text class="fd-lane" x="226" y="22">DECLARED IN</text>',
            '<text class="fd-lane" x="444" y="22">FLAGGED BY</text>',
            '<text class="fd-lane" x="662" y="22">REFUSED BY</text>']
    for n, (title, declared, flagged, refused) in enumerate(_RUNGS):
        y = 34 + n * 66
        cls = "fd-kb" if n == 0 else "fd-box"
        wide += [f'<rect class="{cls}" x="16" y="{y}" width="848" height="54" rx="8"/>',
                 f'<text class="fd-item" x="32" y="{y + 32}">{title}</text>',
                 f'<text class="fd-cmd" x="226" y="{y + 32}">{declared}</text>',
                 f'<text class="fd-cmd" x="444" y="{y + 32}">{flagged}</text>',
                 f'<text class="fd-cmd" x="662" y="{y + 32}">{refused}</text>']
        if n:
            wide.append(_arrow(120, y - 1, 120, y - 11))
    wide.append('<text class="fd-read" x="16" y="314">A rung only withholds: &#8220;none&#8221; is said only after every record was read. '
                'Proved in Lean.</text>')
    tall = []
    for n, (title, declared, flagged, refused) in enumerate(_RUNGS):
        y = 10 + n * 104
        tall.append(_box(10, y, 400, 92, title, [
            ("declared: " + declared, "fd-cmd"), ("flagged: " + flagged, "fd-cmd"),
            ("refused: " + refused, "fd-cmd")], cls="fd-kb" if n == 0 else "fd-box"))
    tall.append('<text class="fd-read" x="10" y="436">A rung only withholds. Proved in Lean.</text>')
    return (_svg("ladder", "fd-wide", 880, 326, LADDER_LABEL, "".join(wide))
            + _svg("ladder", "fd-tall", 420, 448, LADDER_LABEL, "".join(tall)))


RUNGRAPH_LABEL = ("A run's plan is a set of files that are only ever added: a snapshot of each template, the "
                  "splices that place its steps, and a done or skip record per step. Every read folds that set into "
                  "the same graph of steps, with the step to pick up next, whatever order the files are listed in.")


def rungraph():
    # harbor's run when the review skill has spliced its steps (How it works, Skills).
    files = [("templates/22577146….toml", None), ("templates/a8978c34….toml", None),
             ("templates/b574b9c7….toml", None), ("splice-research.1.json", None),
             ("done-research.1~research.json", None), ("splice-change.2.json", None),
             ("splice-change.2~implement~review.1.json", None),
             ("done-change.2~implement~review.1~read-diff.json", None),
             ("done-change.2~implement~review.1~findings.json", None)]
    steps = [(0, "✓ research", "done: attested"),
             (0, "▶ implement", "current: owes unit"),
             (1, "✓ review#1/read-diff", "done: spliced by a skill"),
             (1, "✓ review#1/findings", "done: attested"),
             (0, "  commit", "later: owes the draft"), (0, "  tidy-up", "later")]
    wide = [_box(16, 20, 380, 270, "runs/&lt;run&gt;/plan/", [], cls="fd-box"),
            '<text class="fd-lane" x="30" y="66">ADDED, NEVER EDITED</text>']
    wide += [f'<text class="fd-cmd" x="30" y="{90 + n * 23}">{f}</text>' for n, (f, _) in enumerate(files)]
    wide += [_box(450, 20, 414, 270, "The plan, as every read derives it", [], cls="fd-kb")]
    for n, (ind, s, note) in enumerate(steps):
        wide += [f'<text class="fd-cmd" x="{466 + ind * 22}" y="{72 + n * 38}">{s}</text>',
                 f'<text class="fd-note" x="668" y="{72 + n * 38}">{note}</text>']
    wide += [_arrow(398, 155, 448, 155, read=True),
             '<text class="fd-read" x="404" y="145">fold</text>',
             '<text class="fd-read" x="16" y="322">Same files, same plan, on any machine and in any listing order. '
             'Proved in Lean; the protocol model-checked in TLA+.</text>']
    tall = [_box(10, 10, 400, 262, "runs/&lt;run&gt;/plan/", [], cls="fd-box")]
    tall += [f'<text class="fd-cmd" x="24" y="{58 + n * 24}">{f.replace("done-change.2~implement~", "done-…~")}</text>' for n, (f, _) in enumerate(files)]
    tall += [_arrow(210, 274, 210, 298, read=True), '<text class="fd-read" x="222" y="290">fold</text>',
             _box(10, 300, 400, 220, "The plan, derived on every read", [], cls="fd-kb")]
    for n, (ind, s, note) in enumerate(steps):
        tall += [f'<text class="fd-cmd" x="{24 + ind * 22}" y="{346 + n * 30}">{s}</text>',
                 f'<text class="fd-note" x="250" y="{346 + n * 30}">{note.split(":")[0]}</text>']
    tall.append('<text class="fd-read" x="10" y="548">Same files, same plan. Proved in Lean.</text>')
    return (_svg("rungraph", "fd-wide", 880, 336, RUNGRAPH_LABEL, "".join(wide))
            + _svg("rungraph", "fd-tall", 420, 560, RUNGRAPH_LABEL, "".join(tall)))
