"""The W is one pleated sheet. Coordinates in a 100-unit square."""

FOLDS = (
    # The two downward folds, lit from the left
    (0, ((4, 18), (26, 25), (42, 79), (23, 72))),
    (1, ((42, 79), (32, 46), (50, 19), (50, 54))),
    (0, ((50, 19), (68, 46), (58, 79), (50, 54))),
    (1, ((58, 79), (74, 25), (96, 18), (77, 72))),
    # The turned corner
    (2, ((74, 25), (96, 18), (68, 46))),
)
LIGHT = ('#1F3A2E', '#3F6B55', '#B85C2A')
DARK = ('#EFEBE3', '#9CC3AC', '#E08A52')
THEMED = ('var(--brand)', 'var(--brand-2)', 'var(--accent)')


def paths(colors):
    def points(vertices):
        return ' '.join(f'{x},{y}' for x, y in vertices)
    return ''.join(f'<polygon fill="{colors[face]}" points="{points(v)}"/>' for face, v in FOLDS)


def svg(colors, tile=False):
    background = '<rect width="100" height="100" rx="20" fill="#1F3A2E"/>' if tile else ''
    scale = 'translate(8 8) scale(.84)' if tile else 'scale(1)'
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" role="img">'
            '<title>Writfold</title><desc>A sheet folded into a W with a copper corner.</desc>'
            f'{background}<g transform="{scale}">{paths(colors)}</g></svg>\n')
