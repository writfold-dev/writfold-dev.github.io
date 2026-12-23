"""One captured frame of the terminal (`tmux capture-pane -e -p`) as rows of text for the page.

The colours are the program's own: each one it paints has a class in assets/site.css. A colour that is
not listed stops the build, so a new tone in the harness is looked at and not guessed.
"""
from html import escape
import re

TONES = {
    (145, 141, 132): 'dim', (102, 98, 91): 'f', (217, 119, 87): 'ac', (232, 185, 138): 'am', (93, 187, 116): 'ok',
    (255, 107, 128): 'err', (229, 180, 84): 'warn', (169, 180, 244): 'ho', (124, 196, 208): 'code',
    (201, 239, 210): '', (255, 211, 212): '', (232, 228, 218): '', (250, 248, 242): 'hi',
}
FILLS = {(30, 59, 40): 'add', (75, 35, 40): 'del', (48, 46, 42): 'sel'}
SGR = re.compile(r'\x1b\[([0-9;]*)m')


def rows(capture):
    out, tone, bold, fill = [], '', False, ''
    for line in capture.rstrip('\n').split('\n'):
        spans, at, filled = [], 0, ''
        for mark in [*SGR.finditer(line), None]:
            text = line[at:mark.start() if mark else None]
            if text:
                filled = filled if spans else fill
                # The faint tone is for lines and dots; a word in it is too dim to read on a page.
                shade = 'dim' if tone == 'f' and any(map(str.isalpha, text)) else tone
                spans.append((('b ' if bold else '') + shade, text))
            if not mark:
                break
            at = mark.end()
            codes = [int(code or 0) for code in mark[1].split(';')]
            while codes:
                code = codes.pop(0)
                if code in (38, 48) and codes[0] == 2:
                    colour, codes = tuple(codes[1:4]), codes[4:]
                    table = TONES if code == 38 else FILLS
                    if colour not in table:
                        raise SystemExit(f'a colour scripts/term.py does not know: {code} {colour}')
                    if code == 38:
                        tone = table[colour]
                    else:
                        fill = table[colour]
                elif code == 0:
                    tone, bold, fill = '', False, ''
                elif code == 1:
                    bold = True
                elif code == 22:
                    bold = False
                elif code == 39:
                    tone = ''
                elif code == 49:
                    fill = ''
                else:
                    raise SystemExit(f'an escape scripts/term.py does not know: {code}')
        plain = ''.join(text for _, text in spans)
        if plain and not plain.strip('─'):
            out.append('<span class=hr></span>')
            continue
        row = ''.join(f'<i class="{cls.strip()}">{escape(text)}</i>' if cls.strip() and text.strip() else escape(text)
                      for cls, text in spans)
        out.append(f'<span class={filled}>{row}</span>' if filled else f'<span>{row}</span>')
    return ''.join(out)
