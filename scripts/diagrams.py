"""The ontology ladder as inline SVG, drawn with the site's .fd classes so they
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
