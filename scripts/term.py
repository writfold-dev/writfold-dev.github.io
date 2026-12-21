"""Rows of a terminal frame, wrapped at 120 cells and painted as the harness would paint them.

A row is a tone letter, a space and the text: p plain, c call or prompt, w a call still running,
g receipt (q a partial one), r refusal or failed call, y next, d dim, h host block, a agent row (a leading `❯` is the
picker's focus, `✉ …` at its end is waiting mail; `p ❯ To NAME │ ` is an addressed prompt), `-` and `+` diff
rows, s and t the two status lines (`{>}` sends the rest of s to the right edge); `=` is a rule
and `~` a note that is not terminal output. b is a row of the operator's box: `╭ title{>}right`,
`│ text` (`❯ 1. label  what it means` is the focused option, `$ ` the command, `· ` dim), `╰ keys`. The glyph at the head of a row decides its marks.
"""
from html import escape as e
import re

WIDTH = 120
BASE = {'p': '', 'c': '', 'w': '', 'a': '', 'h': '', 'r': 'err', 'y': 'warn', 'd': 'dim', 'g': 'ok', 'q': 'am', '-': 'del', '+': 'add'}
MARK = {'c': 'ok', 'w': 'am', 'r': 'err', 'h': 'ho'}
GUTTER = re.compile(r'^\s*(?:(?:[⎿●◆✗❯·○?+*>x]|\|_|<>) )?')
CHILD = re.compile(r'^\w+ │ ')
HEAD = re.compile(r'^(●|◆|\*|<>) (\w+)(\([^)]*\))(.*)$')
AGENT = re.compile(r'^(❯?)(\s*)([●○✓✗]) (\S+)(\s+)(.*?)(✉ .*)?$')
OPTION = re.compile(r'^(❯| ) (\d\.(?: \[[x ]\])?) (.*?)(  +.*| · .*)?$')
TO = re.compile(r'❯ (To \S+(?: ✉)?) │ ?(.*)')
GLYPH = {'●': 'ok', '○': 'f', '✓': 'ok', '✗': 'err'}


def wrap(text, width=WIDTH):
    """Greedy rows of at most `width` cells; later rows sit under the first row's gutter."""
    if len(text) <= width:
        return [text]
    indent = ' ' * GUTTER.match(text).end()
    rows, row, first = [], '', True
    for word in text.split(' '):
        if first:
            row, first = word, False
        elif row.strip() and len(row) + 1 + len(word) > width:
            rows.append(row)
            row = indent + word
        else:
            row += ' ' + word
    return rows + [row]


def i(cls, text):
    return f'<i class={cls}>{e(text)}</i>' if cls else e(text)


def first_row(tone, row):
    """The class of a block's rows and the markup of its first row."""
    pad, body = row[:len(row) - len(row.lstrip(' '))], row.lstrip(' ')
    base = BASE[tone]
    if tone in '-+':
        return base, e(body)
    if tone == 'a' and (m := AGENT.match(row)):
        focus, lead, glyph, name, gap, doing, mail = m.groups()
        who = f'<b>{e(name)}</b>' if glyph == '●' else i('am' if glyph == '○' else 'dim', name)
        head = f'{focus and i("ac", focus)}{lead}{i(GLYPH[glyph], glyph)} {who}{gap}{i("dim", doing)}{i("ac", mail) if mail else ""}'
        return ('sel' if focus else ''), head
    if body[:2] in ('⎿ ', '|_'):
        return base, f'{pad}{i("f", body[:2].strip())}{e(body[len(body[:2].strip()):])}'
    if tone in MARK and (m := HEAD.match(body)):
        glyph, name, args, rest = m.groups()
        return '', f'{pad}{i(MARK[tone], glyph)} <b>{name}</b>{e(args)}{i("dim", rest)}'
    if tone == 'c' and body[:2] in ('❯ ', '> '):
        return 'u', f'{i("dim", body[0])}{e(body[1:])}'
    if tone == 'p' and (m := TO.match(body)):
        return '', f'{i("ac", "❯")} {i("am", m[1])}{i("f", " │ ")}{e(m[2])}'
    if tone == 'p' and body[:2] in ('● ', '* ', '❯ ', '> '):
        return '', f'{pad}{i("ac", body[0])}{e(body[1:])}'
    return base, e(row)


def paint(tone, text, width=WIDTH):
    """Rows of one block as (class, markup)."""
    child = CHILD.match(text)
    if child:
        out = []
        for cls, row in paint(tone, text[child.end():], width - child.end()):
            out.append(('', i('f', child.group()) + (f'<span class={cls}>{row}</span>' if cls else row)))
        return out
    lines = wrap(text, width)
    if any(len(row) > width for row in lines):
        raise SystemExit(f'a row that cannot wrap is over {width} cells: {text!r}')
    cls, head = first_row(tone, lines[0])
    return [(cls, head)] + [(cls, e(row)) for row in lines[1:]]


def status(tone, text, width=WIDTH):
    """The boxed status line: where the session is (s), then what it is doing and the keys (t)."""
    left, _, right = text.partition('{>}')
    fields = left.split(' · ')
    moved = 'policy moved' in left
    if tone == 's':
        segs = [('f', '╭─ ')]
        for n, field in enumerate(fields):
            if n:
                segs.append(('f', ' · '))
            if n == 0:
                segs.append(('mo', field))
            elif field.startswith('ctx ') and field.endswith('%-'):
                segs.append(('', field[:-1]))
            elif field.startswith('ctx ') and field.endswith('%'):
                segs += [('', field + ' '), (f'm style=--p:{field[4:]}', ' ' * 8)]
            elif field.startswith('owes') or 'uncertain' in field:
                segs.append(('warn', field))
            else:
                segs.append(('ok' if n == 1 and ':' not in field else '', field))
    else:
        segs = [('f', '╰─ '), ('warn' if 'owed' in fields[0] else 'ac', '» ' + fields[0])]
        if fields[1:]:
            segs.append(('dim', ' · ' + ' · '.join(fields[1:])))
    used = sum(len(t) for _, t in segs)
    if right:
        segs += [('', ' ' * max(2, width - used - len(right))), ('dim', right)]
    out, room = '', width
    for cls, t in segs:
        if len(t) > room:
            t = t[:room - 1] + '…'
        room -= len(t)
        out += e(t) if moved and cls[:1] != 'm' else i(cls, t)
        if not room:
            break
    return 'err' if moved else 'st', out


def box(text):
    """One row of the operator's box, open on the right like the status line."""
    edge, body = text[:1], text[2:]
    if len(body) + 3 > WIDTH:
        raise SystemExit(f'a box row is over {WIDTH} cells: {text!r}')
    if edge == '╭':
        title, _, right = body.partition('{>}')
        gap = ' ' * (WIDTH - 3 - len(title) - len(right))
        return '', f'{i("f", "╭─ ")}{i("warn" if title[:1] == "!" else "ac", title)}{gap}{i("dim", right)}'
    if edge == '╰':
        return '', i('f', '╰─ ') + i('dim', body)
    if m := OPTION.match(body):
        focus, number, label, says = m.groups()
        row = f'{i("ac", focus)} {i("dim", number)} {e(label)}{i("dim", says or "")}'
        return ('sel' if focus == '❯' else ''), i('f', '│  ') + row
    if body[:2] == '$ ':
        return '', f'{i("f", "│  ")}{i("dim", "$")} <b>{e(body[2:])}</b>'
    return '', i('f', '│  ') + (i('dim', body) if body[:2] == '· ' else e(body))


def rows(lines, width=WIDTH):
    out = []
    for line in lines:
        tone, text = line[:1], line[2:]
        if not line:
            out.append('<br>')
            continue
        if tone == '=':
            painted = [('hr', '')]
        elif tone == '~':
            painted = [('note', e(text))]
        elif tone in 'st':
            painted = [status(tone, text, width)]
        elif tone == 'b':
            painted = [box(text)]
        elif tone in BASE:
            painted = paint(tone, text, width)
        else:
            raise SystemExit(f'unknown tone in {line!r}')
        out += [f'<span class={cls}>{row}</span>' if cls else f'<span>{row}</span>' for cls, row in painted]
    return ''.join(out)
