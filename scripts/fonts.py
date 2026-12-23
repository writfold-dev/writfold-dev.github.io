#!/usr/bin/env python3
"""Subset the site's fonts. Authoring only: needs fonttools and brotli, and the three upstream files.

    python3 scripts/fonts.py DIR    # DIR holds Besley[wght].ttf, LibreFranklin[wght].ttf and JetBrainsMono[wght].ttf
                                    # from github.com/google/fonts, ofl/besley, ofl/librefranklin, ofl/jetbrainsmono

signs.woff2 is drawn here: the terminal's signs that JetBrains Mono has not, or draws unlike a terminal (❯), on its cell.
"""
from math import cos, pi, sin
from pathlib import Path
import sys

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

OUT = Path(__file__).resolve().parent.parent / 'assets'
TEXT = ''.join(map(chr, range(32, 127))) + '\u00a0©·×–—‘’“”…−'
TERMINAL = TEXT + '●◆»│╭╰─█→←↑↓▪■'


def cut(source, name, text, axes, features):
    font = TTFont(source)
    options = Options()
    options.layout_features = features
    options.flavor = 'woff2'
    subsetter = Subsetter(options)
    subsetter.populate(text=text)
    subsetter.subset(font)
    font = instantiateVariableFont(font, axes)
    font.flavor = 'woff2'
    font.save(OUT / name)
    print(name, (OUT / name).stat().st_size)


def shape(*outlines):
    pen = TTGlyphPen(None)
    for points in outlines:
        pen.moveTo(points[0])
        for point in points[1:]:
            pen.lineTo(point)
        pen.closePath()
    return pen.glyph()


def ring(radius, turn):
    return [(round(300 + radius * cos(turn * n * pi / 24)), round(365 + radius * sin(turn * n * pi / 24))) for n in range(48)]


def signs():
    slant = [(150, 130), (520, 130), (450, 600), (80, 600)]
    inner = [(192, 178), (128, 552), (410, 552), (464, 178)]
    glyphs = {
        '.notdef': shape(), 'space': shape(),
        'circle': shape(ring(205, -1), ring(150, 1)),
        'cross': shape([(85, 110), (290, 312), (470, 60), (530, 105), (342, 368), (520, 610), (455, 660), (290, 432),
                        (140, 640), (80, 585), (238, 376), (35, 160)]),
        'check': shape([(75, 330), (125, 375), (235, 240), (470, 640), (535, 605), (250, 115), (215, 115)]),
        'result': shape([(200, 1020), (260, 1020), (260, 395), (520, 395), (520, 335), (200, 335)]),
        'prompt': shape([(150, 700), (225, 740), (455, 365), (225, -10), (150, 30), (355, 365)]),
        'lit': shape(slant), 'unlit': shape(slant, inner),
    }
    font = FontBuilder(1000, isTTF=True)
    font.setupGlyphOrder(list(glyphs))
    font.setupCharacterMap({32: 'space', 0x25CB: 'circle', 0x2717: 'cross', 0x2713: 'check', 0x23BF: 'result', 0x276F: 'prompt',
                            0x25B0: 'lit', 0x25B1: 'unlit'})
    font.setupGlyf(glyphs)
    font.setupHorizontalMetrics({name: (600, glyph.xMin if glyph.numberOfContours else 0) for name, glyph in glyphs.items()})
    font.setupHorizontalHeader(ascent=1020, descent=-300)
    font.setupNameTable({'familyName': 'Writfold Signs', 'styleName': 'Regular'})
    font.setupOS2(sTypoAscender=1020, sTypoDescender=-300, usWinAscent=1020, usWinDescent=300)
    font.setupPost()
    font.font.flavor = 'woff2'
    font.save(OUT / 'signs.woff2')
    print('signs.woff2', (OUT / 'signs.woff2').stat().st_size)


def main():
    src = Path(sys.argv[1])
    cut(src / 'Besley[wght].ttf', 'besley.woff2', TEXT, {'wght': 600}, ['kern', 'liga', 'mark'])
    cut(src / 'LibreFranklin[wght].ttf', 'franklin.woff2', TEXT, {'wght': (400, 700)}, ['kern', 'liga', 'mark'])
    cut(src / 'JetBrainsMono[wght].ttf', 'mono.woff2', TERMINAL, {'wght': (400, 700)}, ['kern', 'mark'])
    signs()


if __name__ == '__main__':
    main()
