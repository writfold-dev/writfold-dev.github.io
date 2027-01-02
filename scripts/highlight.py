"""Small, zero-dependency syntax highlighters for shell, TOML, JSONL, and verdict output."""
from html import escape
import re

SH_TOKEN = re.compile(
    r'(?P<com>#[^\n]*)'
    r'|(?P<str>"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\')'
    r'|(?P<op>\|\||\||&&|;|\\(?=\n))'
    r'|(?P<flag>--?[A-Za-z0-9][A-Za-z0-9_-]*(?:=[^\s|&;]+)?)'
    r'|(?P<cmd>\b(?:tally|haft|reel|stride|seam|strop|kerf|duckdb|git|tauten|claude|agy|pi)\b)'
)

JSON_TOKEN = re.compile(
    r'(?P<key>"(?:\\.|[^"\\])*"(?=\s*:))'
    r'|(?P<str>"(?:\\.|[^"\\])*")'
    r'|(?P<kw>\b(?:true|false|null)\b)'
    r'|(?P<num>-?\b\d+(?:\.\d+)?\b)'
)

TOML_TOKEN = re.compile(
    r'(?P<com>#[^\n]*)'
    r'|(?P<sec>^\s*\[+[^\]]+\]+)'
    r'|(?P<str>"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\')'
    r'|(?P<key>^\s*[A-Za-z0-9_.-]+(?=\s*=))'
    r'|(?P<kw>\b(?:true|false)\b)'
    r'|(?P<num>\b\d+\b)',
    re.M,
)

OUT_TOKEN = re.compile(
    r'(?P<ok>\b(?:PASS|Intact|Yes|Allow|Satisfied|Active|Sealed|Verified|green|ok)\b|✓)'
    r'|(?P<warn>\b(?:Stale|Unknown|Modified|Uncertain|WARN|Superseded|CONFIRM|PRE-CUT|provisional)\b|◆)'
    r'|(?P<err>\b(?:Deny|Gone|No|FAIL|Retired|Refuted|Blocked|RED|TALLY_E\d+)\b|✗)'
    r'|(?P<key>\b[a-z][a-z0-9_-]*:(?=\s))'
)


def _sub(pattern, text, classify):
    out, pos = [], 0
    for m in pattern.finditer(text):
        if m.start() > pos:
            out.append(escape(text[pos:m.start()]))
        cls = classify(m)
        chunk = escape(m.group(0))
        out.append(f'<span class="{cls}">{chunk}</span>' if cls else chunk)
        pos = m.end()
    if pos < len(text):
        out.append(escape(text[pos:]))
    return ''.join(out)


def highlight(lang, code):
    code = code.strip('\n')
    if lang == 'sh':
        def cls(m):
            k = m.lastgroup
            if k == 'cmd':
                return 's-haft' if m.group(0) == 'haft' else 's-cmd'
            return {'com': 's-com', 'str': 's-str', 'op': 's-op', 'flag': 's-flag'}[k]
        return _sub(SH_TOKEN, code, cls)
    if lang == 'jsonl':
        return _sub(JSON_TOKEN, code, lambda m: {'key': 's-key', 'str': 's-str', 'kw': 's-kw', 'num': 's-num'}[m.lastgroup])
    if lang == 'toml':
        return _sub(TOML_TOKEN, code, lambda m: {'com': 's-com', 'sec': 's-cmd', 'str': 's-str', 'key': 's-key', 'kw': 's-kw', 'num': 's-num'}[m.lastgroup])
    if lang == 'out':
        return _sub(OUT_TOKEN, code, lambda m: {'ok': 's-ok', 'warn': 's-warn', 'err': 's-err', 'key': 's-key'}[m.lastgroup])
    return escape(code)


def code_card(badge, lang, code, tone='', copyable=True, label=None):
    raw = code.strip('\n')
    tone_cls = f' tone-{tone}' if tone else ''
    copy_btn = (
        f'<button type="button" class="code-copy" data-copy="{escape(raw)}" aria-label="Copy {escape(badge)}" hidden>Copy</button>'
        if copyable else ''
    )
    aria = escape(label or badge)
    return (
        f'<figure class="code-card{tone_cls}">'
        f'<div class="code-head"><span class="code-badge">{escape(badge)}</span>{copy_btn}</div>'
        f'<pre tabindex="0" role="region" aria-label="{aria}"><code>{highlight(lang, raw)}</code></pre>'
        f'</figure>'
    )
