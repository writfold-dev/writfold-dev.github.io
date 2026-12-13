"""An ordered, reflowable figure. SVG is only the ink; all labels are HTML."""

# One Harbor example from docs/guide/ontology-journey.md, from kind to gate.
RUNGS = (
    ('Taxonomy', 'A service is a kind of workload.', 'kinds/ · is_a', 'vocab check', 'record asset',
     '<path d="M46 23v12H23v12m23-12h23v12"/><path class="wash" d="M31 7h30v16H31zM8 47h30v16H8z"/>'
     '<path class="spot" d="M54 47h30v16H54z"/>'),
    ('Ontology', 'Each service needs one owning team.', 'relations/ · each_from', 'vocab check', 'record link',
     '<path d="M33 35h29m-7-6 7 6-7 6"/><circle class="wash" cx="19" cy="35" r="14"/>'
     '<path class="wash" d="M63 21h26v28H63z"/><circle class="spot" cx="76" cy="35" r="5"/>'),
    ('Knowledge base', 'The Harbor team owns the Harbor API.', 'inventory/', 'find --where', 'record asset or link',
     '<path class="wash" d="M18 19 61 7l14 43-43 13z"/><path class="sheet" d="M32 11h31l12 12v39H32z"/>'
     '<path class="spot" d="M63 11v12h12z"/><path d="M41 31h23M41 40h23M41 49h14"/>'),
    ('Guardrails', 'A stale receipt blocks retirement of the API.', 'gates/ · [needs]', 'gate status', 'status --set',
     '<path class="wash" d="M46 5 72 15v17q0 20-26 33Q20 52 20 32V15z"/>'
     '<path class="tick" d="m33 33 9 9 18-20"/>'),
)


def ladder():
    items = []
    for i, (title, example, declaration, read, write, art) in enumerate(RUNGS, 1):
        items.append(f'''<li>
          <svg viewBox="0 0 92 70" aria-hidden="true">{art}</svg>
          <h3><span>0{i}</span>{title}</h3><p>{example}</p>
          <dl><dt>Files</dt><dd>{declaration}</dd><dt>Read</dt><dd>{read}</dd><dt>Write</dt><dd>{write}</dd></dl>
        </li>''')
    return '<ol class="ladder" aria-label="From kinds to guardrails">' + ''.join(items) + '</ol>'
