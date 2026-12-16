"""Linked chapter markers. Only the ink is SVG; the labels are selectable text."""

INK = {
    'read': '<path class="wash" d="M16 10h38l10 10v38H16z"/><path d="M54 10v10h10M25 23h17m-17 9h12m-12 9h9"/>'
            '<circle class="sheet" cx="56" cy="39" r="14"/><path d="M66 49l12 12M50 39h12"/><circle class="spot" cx="56" cy="39" r="3"/>',
    'edit': '<path class="wash" d="M16 10h44v48H16z"/><path d="M25 22h10m-10 12h10m-5-5v10m10-17h12m-12 12h7"/>'
            '<path class="sheet" d="M44 56l4-13 26-26 9 9-26 26z"/><path class="spot" d="M44 56l4-13 9 9zM68 23l6-6 9 9-6 6z"/>',
    'branch': '<path d="M23 16v38m0-12c0-22 44-5 44-26"/><circle class="wash" cx="23" cy="15" r="8"/>'
              '<circle class="wash" cx="23" cy="54" r="8"/><circle class="spot" cx="67" cy="15" r="8"/><path d="M45 44h30v13H57l-7 6v-6h-5z"/>',
    'run': '<rect class="wash" x="11" y="10" width="62" height="46" rx="5"/><path d="M12 21h60M18 16h2m5 0h2m-6 13 9 7-9 7m15 0h8"/>'
           '<circle class="sheet" cx="66" cy="47" r="15"/><path class="tick" d="M59 47l5 5 10-11"/>',
    'resume': '<path class="wash" d="M14 13h43v45H14z"/><path d="M23 23h20m-20 9h13m-13 9h11"/>'
              '<circle class="sheet" cx="61" cy="41" r="20"/><path d="M61 28v13l10 6"/><circle class="spot" cx="61" cy="41" r="3"/>',
    'install': '<path class="wash" d="M12 36l10-13h48l10 13v21H12z"/><path class="sheet" d="M12 36h22l4 8h16l4-8h22v21H12z"/>'
               '<path class="spot" d="M42 6h8v17h8L46 36 34 23h8z"/>',
    'share': '<path class="wash" d="M9 12h43v33H9z"/><path class="sheet" d="M41 25h42v33H41z"/>'
             '<path d="M9 20h43m-11 13h42"/><path class="tick" d="M22 32v17h11m-5-5 5 5-5 5M68 45H54m5-5-5 5 5 5"/>',
    'note': '<path class="wash" d="M18 19 61 7l14 43-43 13z"/><path class="sheet" d="M32 11h31l12 12v39H32z"/>'
            '<path class="spot" d="M63 11v12h12z"/><path d="M41 31h23M41 40h23M41 49h14"/>',
    'guard': '<path class="wash" d="M46 5 72 15v17q0 20-26 33Q20 52 20 32V15z"/>'
             '<path class="tick" d="m33 33 9 9 18-20"/>',
    'proof': '<path class="wash" d="M10 13l36 6 36-6v42l-36 6-36-6z"/><path d="M46 19v42m-28-37 20 3m-20 6 20 3m-20 6 12 2"/>'
             '<path class="tick" d="M55 37l6 6 13-16"/>',
}


def route(*stops):
    links = ''.join(f'<a href="#{sid}"><svg viewBox="0 0 92 70" aria-hidden="true">{INK[icon]}</svg>{title}</a>'
                    for sid, title, icon in stops)
    return f'<nav class="route" aria-label="On this page">{links}</nav>'
