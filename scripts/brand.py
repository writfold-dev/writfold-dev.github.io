"""Render the avatar, web icons and social card locally; not a build dependency."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from build_pages import VERSION
from mark import FOLDS, DARK, LIGHT, svg

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'assets'
FOREST, SAGE, COPPER = LIGHT
PAPER = '#F7F4ED'


def symbol(size):
    image = Image.new('RGB', (size * 4, size * 4), FOREST)
    draw = ImageDraw.Draw(image)
    for face, vertices in FOLDS:
        points = [(round(size * (.52 + .0296 * x)), round(size * (.57 + .0296 * y))) for x, y in vertices]
        draw.polygon(points, fill=DARK[face])
    return image.resize((size, size), Image.Resampling.LANCZOS)


def card(version):
    image = Image.new('RGB', (1200, 630), PAPER)
    draw = ImageDraw.Draw(image)
    # Registration marks and dotted drafting paper echo the home page folio.
    for x in range(62, 345, 18):
        for y in range(104, 536, 18):
            draw.ellipse((x-1, y-1, x+1, y+1), fill='#BAC6B9')
    for x in (62, 332):
        for y in (104, 518):
            draw.line((x-8, y, x+8, y), fill=SAGE, width=2)
            draw.line((x, y-8, x, y+8), fill=SAGE, width=2)
    icon = symbol(280)
    mask = Image.new('L', icon.size)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, 279, 279), 52, fill=255)
    image.paste(icon, (57, 172), mask)
    serif = ImageFont.truetype('DejaVuSerif.ttf', 54)
    mono = ImageFont.truetype('DejaVuSansMono.ttf', 18.6)
    draw.text((397, 132), 'writfold', fill=FOREST, font=ImageFont.truetype('DejaVuSans-Bold.ttf', 32))
    badge = 'CODING AGENT · DESIGN PREVIEW' if '-' in version else 'CODING AGENT · RELEASE'
    draw.text((1126, 140), badge, anchor='ra', fill='#9A4A1E', font=mono)
    draw.text((394, 208), 'An agent that', fill=FOREST, font=serif)
    draw.text((394, 282), 'can\u2019t skip the checks.', fill='#9A4A1E', font=serif)
    draw.line((399, 401, 1126, 401), fill='#C8CEC4', width=2)
    # Keep the full dev suffix at x=602.5 for the independent release check.
    base, marker, suffix = version.partition('-dev.')
    prefix = 'CORE   ' + base + marker
    if marker:
        draw.text((602.5 - mono.getlength(prefix), 440), prefix, fill=FOREST, font=mono)
        draw.text((602.5, 440), suffix, fill=FOREST, font=mono)
    else:
        draw.text((399, 440), prefix, fill=FOREST, font=mono)
    draw.text((1126, 440), 'writfold.dev', anchor='ra', fill=FOREST, font=mono)
    return image


if __name__ == '__main__':
    for filename, colors, tile in [('writfold-icon', LIGHT, False), ('writfold-icon-dark', DARK, False),
                                   ('favicon', DARK, True)]:
        (ASSETS / (filename + '.svg')).write_text(svg(colors, tile))
    symbol(1024).save(ROOT / 'writfold-avatar.png', optimize=True)
    card(VERSION).save(ASSETS / 'og-image.png', optimize=True)
