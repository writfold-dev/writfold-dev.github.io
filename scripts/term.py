"""One captured frame of the terminal (`tmux capture-pane -e -p`) as rows of text for the page.

The colours are the program's own: each one it paints has a class in assets/site.css. A colour that is
not listed stops the build, so a new tone in the harness is looked at and not guessed.
"""
from html import escape
import re

TONES = {
    (133, 139, 152): 'dim', (80, 85, 98): 'f', (240, 93, 59): 'ac', (212, 163, 102): 'am', (78, 192, 122): 'ok',
    (244, 88, 106): 'err', (234, 182, 66): 'warn', (126, 158, 240): 'ho', (102, 197, 219): 'code',
    (195, 240, 212): '', (255, 207, 213): '', (229, 231, 236): '', (213, 216, 224): '', (245, 246, 249): 'hi',
    (19, 20, 23): 'ink',
    # Desaturated Swiss syntax tones
    (110, 116, 131): 'dim', (142, 148, 163): 'dim',
    (227, 112, 128): 'sk', (110, 217, 149): 'sf', (137, 201, 142): 'ss',
    (179, 155, 240): 'sn', (106, 196, 216): 'st',
}
FILLS = {
    (22, 48, 34): 'add', (61, 28, 34): 'del', (27, 29, 34): 'band', (35, 38, 46): 'sel',
    (240, 93, 59): 'tabopen', (244, 88, 106): 'tabdanger', (36, 39, 47): 'tabwait', (234, 182, 66): 'modeopen',
}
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
