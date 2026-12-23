#!/usr/bin/env bash
# Offline tests for install.sh. Serves a fake release from a loopback HTTP
# server and runs the installer in an emptied environment: its own HOME,
# XDG_* folders and TMPDIR, a PATH of symlinked tools, and a fake `claude`
# that logs its arguments. Nothing here touches the real ~/.claude or
# ~/.local/bin.
#
#   bash scripts/test_install.sh                    # every shell found: dash, bash, bash --posix, busybox
#   SHELLS=dash ONLY=t_current bash scripts/test_install.sh
#   UPDATE_EXPECTED=1 SHELLS=dash bash scripts/test_install.sh   # rewrite scripts/install_tests/expected/
#
# The screens are compared byte for byte with scripts/install_tests/expected/,
# after temporary paths, the server's address and "(WSL)" are replaced.
#
# Checked by hand on 27 November 2026 with Claude Code 2.1.332 (#185):
# `claude plugin marketplace add` and `claude plugin install` with
# CLAUDE_CONFIG_DIR set write only under that directory (plugins/,
# settings.json, .claude.json, backups/); ~/.claude was not touched.
set -u

HERE="$(cd "$(dirname "$0")" && pwd)"
SRC="$HERE/../install.sh"
TERMINAL="$HERE/install_tests/terminal.py"
EXPECTED="$HERE/install_tests/expected"
# Under /tmp whatever TMPDIR says: a screen wraps by the length of its paths.
WORK="$(mktemp -d /tmp/wit.XXXXXX)"
SERVER_PID=""
finish() {
    [ -z "$SERVER_PID" ] || kill "$SERVER_PID" 2>/dev/null
    chmod -R u+w "$WORK" 2>/dev/null
    rm -rf "$WORK"
}
trap finish EXIT

# ---- Checks ---------------------------------------------------------------
# Each test runs beside the others and appends one line a check to its log.

ok() { echo P >>"$LOG"; }
bad() {
    {
        printf 'F [%s %s] %s\n' "$SH_NAME" "$NAME" "$*"
        [ ! -f "${OUT:-}" ] || sed 's/^/    | /' "$OUT" | head -n 60
    } >>"$LOG"
}
check() { # check DESCRIPTION COMMAND...
    local what="$1"; shift
    if "$@"; then ok; else bad "$what"; fi
}
is() { check "$1: '$2' is '$3'" [ "$2" = "$3" ]; }
out_has() { grep -qF -- "$1" "$OUT"; }
out_lacks() { ! grep -qF -- "$1" "$OUT"; }
requests() { grep -c '"GET ' "$WORK/http.log"; }
claude_calls() { if [ -f "$HOME_T/claude.log" ]; then wc -l <"$HOME_T/claude.log" | tr -d ' '; else echo 0; fi; }
# This test's own requests: every release version it fetched is asked of a
# base address of its own.
my_requests() { grep -o "\"GET /$ID/[^ ]*" "$WORK/http.log" | sed "s|\"GET /$ID/||"; }
sum_of() { sha256sum "$1" | cut -d' ' -f1; }
# Names and bytes of everything under the home folder and the temporary one.
state_of() { (cd "$ROOM" && find home tmp -type f -exec sha256sum {} + 2>/dev/null; cd "$ROOM" && find home tmp | sort) ; }
nothing_written() { [ ! -e "$HOME_T/.local" ] && [ -z "$(ls -A "$TMP_T")" ] && [ ! -e "$HOME_T/.claude" ]; }
no_leftovers() {
    [ -z "$(ls -A "$TMP_T")" ] && [ -z "$(ls -A "$PREFIX" 2>/dev/null | grep -vxE 'writfold(-agent|-crawl)?')" ]
}
one_next() { is "$1: one next: row" "$(grep -c 'next:' "$OUT")" 1; }

# screen NAME: the output is the expected screen.
screen() {
    local got="$ROOM/screen" want="$EXPECTED/$1.txt"
    python3 -I "$TERMINAL" show "$OUT" \
        | sed -e "s|$ROOM|/room|g" -e 's| (WSL)||g' -e "s/folder $(id -un) can write/folder you can write/" >"$got"
    [ -z "$(tail -c 1 "$got")" ] || echo >>"$got"
    if [ "${UPDATE_EXPECTED:-}" = 1 ]; then
        cp "$got" "$want"
    elif cmp -s "$got" "$want"; then
        ok
    else
        bad "screen $1 differs: $(diff "$want" "$got" | head -n 12)"
    fi
}

# ---- Fake releases ---------------------------------------------------------

NAMES="writfold writfold-agent writfold-crawl"
asset() { printf '%s-x86_64-linux-musl' "$1"; }
# Each file is padded with a comment to a length near a tenth of the real one,
# so a size column has something to say.
length_of() {
    case "$1" in
        writfold) echo 1187000 ;;
        writfold-agent) echo 1709000 ;;
        *) echo 304000 ;;
    esac
}
publish() { # publish VERSION NAME BODY
    local d="$WORK/www/v$1" a at
    a="$(asset "$2")"
    mkdir -p "$d"
    printf '#!/bin/sh\n%s\n#' "$3" >"$d/$a"
    at="$(wc -c <"$d/$a")"
    head -c "$(($(length_of "$2") - at - 1))" /dev/zero | tr '\0' '#' >>"$d/$a"
    echo >>"$d/$a"
    printf '%s  %s\n' "$(sum_of "$d/$a")" "$a" >"$d/$a.sha256"
}
wrong_sum() { printf '%064d  %s\n' 0 "$(asset "$2")" >"$WORK/www/v$1/$(asset "$2").sha256"; }
for name in $NAMES; do
    for v in 9.9.9 9.9.8 6.6.1 6.6.2 6.6.3 3.3.3 8.8.8; do publish "$v" "$name" "echo \"$name $v\""; done
done
# The agent's `choose` here draws nothing: it logs its arguments, one a line,
# and answers and exits as the test says.
for v in 9.9.9 9.9.8 7.7.7; do
    publish "$v" writfold-agent "if [ \"\${1:-}\" = choose ]; then
    printf '%s\\n' \"\$@\" >>\"\$HOME/choose.log\"
    [ ! -f \"\$HOME/choose.answer\" ] || cat \"\$HOME/choose.answer\"
    code=0; [ ! -f \"\$HOME/choose.exit\" ] || code=\"\$(cat \"\$HOME/choose.exit\")\"
    exit \"\$code\"
fi
echo \"writfold-agent $v\""
done
# A release whose crawler is not the file its .sha256 names.
publish 7.7.7 writfold 'echo "writfold 7.7.7"'
publish 7.7.7 writfold-crawl 'echo "writfold-crawl 7.7.7"'
wrong_sum 7.7.7 writfold-crawl
wrong_sum 6.6.1 writfold; wrong_sum 6.6.2 writfold-agent; wrong_sum 6.6.3 writfold-crawl
publish 3.3.3 writfold-agent 'exit 1'
rm "$WORK/www/v8.8.8/$(asset writfold-agent)" "$WORK/www/v8.8.8/$(asset writfold-agent).sha256"
sha_in() { cut -d' ' -f1 "$WORK/www/v$1/$(asset "$2").sha256"; }
NEW_SHA="$(sha_in 9.9.9 writfold)"
AGENT_SHA="$(sha_in 9.9.9 writfold-agent)"
CRAWL_SHA="$(sha_in 9.9.9 writfold-crawl)"

# One server; `/t12/v9.9.9/x` is `v9.9.9/x`, so a test can count its own requests.
cat >"$WORK/serve.py" <<'PY'
import functools, http.server, re, sys

class Handler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        return super().translate_path(re.sub(r"^/[^/]*(?=/v)", "", path))

with http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=sys.argv[1])) as server:
    print(server.server_address[1], flush=True)
    server.serve_forever()
PY
python3 -I "$WORK/serve.py" "$WORK/www" >"$WORK/port" 2>"$WORK/http.log" &
SERVER_PID=$!
for _ in $(seq 100); do [ -s "$WORK/port" ] && break; sleep 0.05; done
PORT="$(cat "$WORK/port")"
[ -n "$PORT" ] || { echo "test_install: the server did not start" >&2; exit 2; }

# ---- The installer under test: install.sh stamped the way a release does --

stamp() { # stamp VERSION SHA256 AGENT_SHA256 CRAWL_SHA256 <install.sh >stamped
    sed -e "s/^WRITFOLD_DEFAULT_SIZE=.*/WRITFOLD_DEFAULT_SIZE=\"$(length_of writfold)\"/" \
        -e "s/^WRITFOLD_DEFAULT_AGENT_SIZE=.*/WRITFOLD_DEFAULT_AGENT_SIZE=\"$(length_of writfold-agent)\"/" \
        -e "s/^WRITFOLD_DEFAULT_CRAWL_SIZE=.*/WRITFOLD_DEFAULT_CRAWL_SIZE=\"$(length_of writfold-crawl)\"/" \
        -e "s/^WRITFOLD_DEFAULT_VERSION=.*/WRITFOLD_DEFAULT_VERSION=\"$1\"/" \
        -e "s/^WRITFOLD_DEFAULT_SHA256=.*/WRITFOLD_DEFAULT_SHA256=\"$2\"/" \
        -e "s/^WRITFOLD_DEFAULT_AGENT_SHA256=.*/WRITFOLD_DEFAULT_AGENT_SHA256=\"$3\"/" \
        -e "s/^WRITFOLD_DEFAULT_CRAWL_SHA256=.*/WRITFOLD_DEFAULT_CRAWL_SHA256=\"$4\"/"
}
INSTALLER="$WORK/install.sh"
stamp 9.9.9 "$NEW_SHA" "$AGENT_SHA" "$CRAWL_SHA" <"$SRC" >"$INSTALLER"
ONES="$(printf '%064d' 1)"
stamp 9.9.9 "$ONES" "$AGENT_SHA" "$CRAWL_SHA" <"$SRC" >"$WORK/badpin-writfold.sh"
stamp 9.9.9 "$NEW_SHA" "$ONES" "$CRAWL_SHA" <"$SRC" >"$WORK/badpin-writfold-agent.sh"
stamp 9.9.9 "$NEW_SHA" "$AGENT_SHA" "$ONES" <"$SRC" >"$WORK/badpin-writfold-crawl.sh"

# ---- Emptied environment: PATH holds only symlinks to the tools needed ----

mkbin() { # mkbin DIR TOOL...
    local d="$1" t p; shift
    mkdir -p "$d"
    for t in "$@"; do
        p="$(command -v "$t")" || { echo "test_install: missing tool $t" >&2; exit 2; }
        ln -s "$p" "$d/$t"
    done
}
tool() { # tool DIR NAME BODY: a stand-in of one tool, put first on PATH
    mkdir -p "$1"
    printf '#!/bin/sh\n%s\n' "$3" >"$1/$2"
    chmod 755 "$1/$2"
}
COMMON="sh cat awk sed tr tail chmod mv mkdir rmdir mktemp rm uname id grep env stty wc df"
# shellcheck disable=SC2086
{
    mkbin "$WORK/bin-all" $COMMON curl wget sha256sum
    mkbin "$WORK/bin-wget" $COMMON wget sha256sum
    mkbin "$WORK/bin-shasum" $COMMON curl shasum perl
    mkbin "$WORK/bin-nohash" $COMMON curl
    mkbin "$WORK/bin-nofetch" $COMMON sha256sum
}
tool "$WORK/claude-ok" claude 'echo "$*" >>"$HOME/claude.log"; echo "claude says hello"'
tool "$WORK/claude-fail" claude 'echo "$*" >>"$HOME/claude.log"; echo "Error: no such marketplace" >&2; exit 1'
tool "$WORK/uname-arm" uname 'case "$1" in -m) echo aarch64 ;; *) echo Linux ;; esac'
tool "$WORK/uname-mac" uname 'case "$1" in -m) echo arm64 ;; *) echo Darwin ;; esac'
tool "$WORK/uname-win" uname 'case "$1" in -m) echo x86_64 ;; *) echo MINGW64_NT ;; esac'

# github.com is the loopback release here: the screens are the ones a person
# sees, and no test reaches the network.
for client in curl wget; do
    tool "$WORK/net-$client" "$client" "n=\$#
while [ \$n -gt 0 ]; do
    a=\$1; shift; n=\$((n - 1))
    case \$a in
        --proto|--proto-redir) shift; n=\$((n - 1)); continue ;;
        --tlsv1.2) continue ;;
        https://github.com/writfold-dev/writfold/releases/download/*) a=\$RELEASE/\${a#*/download/} ;;
    esac
    set -- \"\$@\" \"\$a\"
done
exec $(command -v "$client") \"\$@\""
done

# A room of its own for each run of a test.
fresh() {
    ROOM="$(mktemp -d "$WORK/r/XXXXXXXX")"
    ID="${ROOM##*/}"
    HOME_T="$ROOM/home"; TMP_T="$ROOM/tmp"; OUT="$ROOM/out"
    mkdir -p "$HOME_T" "$TMP_T"
    PREFIX="$HOME_T/.local/bin"
    PATH_T="$WORK/claude-ok:$WORK/net-curl:$WORK/bin-all"
    SCRIPT="$INSTALLER"
    EXTRA_ENV=()
    RELEASE="http://127.0.0.1:$PORT/$ID"
}
environment() {
    ENVIRONMENT=(env --default-signal=INT,QUIT,HUP,TERM -i
        HOME="$HOME_T" XDG_CONFIG_HOME="$HOME_T/.config" XDG_STATE_HOME="$HOME_T/.local/state"
        XDG_DATA_HOME="$HOME_T/.local/share" XDG_CACHE_HOME="$HOME_T/.cache"
        PATH="$PATH_T" TMPDIR="$TMP_T" LANG=C.UTF-8 TERM=xterm
        RELEASE="$RELEASE" "${EXTRA_ENV[@]}")
}
# run ARGS...: no controlling terminal, stdin at /dev/null.
run() {
    environment
    setsid -w "${ENVIRONMENT[@]}" "$SH_PATH" "$SCRIPT" "$@" </dev/null >"$OUT" 2>&1
    RC=$?
}
# run_piped ARGS...: the script arrives on stdin, as under `curl | sh`.
run_piped() {
    environment
    setsid -w "${ENVIRONMENT[@]}" "$SH_PATH" -s -- "$@" <"$SCRIPT" >"$OUT" 2>&1
    RC=$?
}
# run_tty COLS ARGS...: `curl | sh` with a controlling terminal.
run_tty() {
    local cols="$1"; shift
    environment
    python3 -I "$TERMINAL" run "$cols" "$OUT" -- \
        "${ENVIRONMENT[@]}" sh -c 'trap : INT; cat "$1" | { shift; "$@"; }' - "$SCRIPT" "$SH_PATH" -s -- "$@"
    RC=$?
}
# What the fake `choose` answers, and whether it was run.
tick() { printf '%s\n' "$@" >"$HOME_T/choose.answer"; }
choose_exit() { echo "$1" >"$HOME_T/choose.exit"; }
asked() { [ -e "$HOME_T/choose.log" ]; }
not_asked() { [ ! -e "$HOME_T/choose.log" ]; }
given() { grep -qxF -- "$1" "$HOME_T/choose.log" 2>/dev/null; }
version_at() { "$PREFIX/$1" --version 2>/dev/null; }
# old_install VERSION NAME...: files as an earlier run left them.
old_install() {
    local v="$1" name; shift
    mkdir -p "$PREFIX"
    for name in "$@"; do
        cp "$WORK/www/v$v/$(asset "$name")" "$PREFIX/$name"
        chmod 755 "$PREFIX/$name"
    done
}
ESC="$(printf '\033')"
CR="$(printf '\r')"
no_escape() { ! grep -q "$ESC" "$OUT"; }
no_return() { ! grep -q "$CR" "$OUT"; }

# ---- The tests -------------------------------------------------------------

t_fresh() {
    fresh; run_piped
    is "exit" "$RC" 0
    for name in writfold writfold-agent; do
        is "$name mode" "$(stat -c %a "$PREFIX/$name" 2>/dev/null)" 755
        is "$name bytes" "$(sum_of "$PREFIX/$name")" "$(sha_in 9.9.9 "$name")"
    done
    check "no crawler" [ ! -e "$PREFIX/writfold-crawl" ]
    check "no leftovers" no_leftovers
    is "claude not called" "$(claude_calls)" 0
    check "no escape" no_escape
    check "no carriage return" no_return
    is "only the install folder in home" "$(ls -A "$HOME_T")" ".local"
    check "the last row starts with the export line" \
        grep -q '^    next: export PATH="$HOME/.local/bin:$PATH" ' <(tail -n 2 "$OUT")
    check "and it names writfold and /login" grep -q 'writfold, then /login' <(tail -n 1 "$OUT")
    screen fresh
}

t_fresh_on_path() {
    fresh; PATH_T="$PREFIX:$PATH_T"; run
    is "exit" "$RC" 0
    check "no PATH advice" out_lacks "not on your PATH"
    is "the last row" "$(tail -n 1 "$OUT" | cut -c1-22)" "    next: go to a proj"
    check "names /login" out_has "type writfold, then /login"
    fresh; mkdir -p "$ROOM/first"; tool "$ROOM/first" writfold 'echo other'; PATH_T="$ROOM/first:$PREFIX:$PATH_T"; run
    check "a writfold that shadows is named" out_has "another writfold comes first on your PATH"
    fresh; EXTRA_ENV=(SHELL=/usr/bin/fish); run
    check "fish gets its own line" out_has 'next: fish_add_path "$HOME/.local/bin"'
}

t_terminal() {
    fresh; run_tty 100
    is "exit" "$RC" 0
    check "both installed" [ -x "$PREFIX/writfold" -a -x "$PREFIX/writfold-agent" ]
    check "no question of the script's own" out_lacks "[y/N]"
    check "the list is asked for" asked
    is "claude not called" "$(claude_calls)" 0
    check "nothing ticked: says so" out_has "nothing optional was added"
    check "nothing ticked: no crawler" [ ! -e "$PREFIX/writfold-crawl" ]
    check "colour: 16" out_has "$ESC[22;32m"
    check "the arriving row is rewritten" out_has "downloading"
    screen fresh-tty
}

t_list_arguments() {
    fresh; run_tty 100
    check "choose is the first word" [ "$(head -n 1 "$HOME_T/choose.log")" = choose ]
    check "title" given "Optional"
    check "the plugin row" given "plugin"
    check "the crawler row" given "crawl"
    check "the first command, exactly" given '$ claude plugin marketplace add writfold-dev/writfold'
    check "the second command, exactly" given '$ claude plugin install writfold@writfold'
    check "Claude Code's folder" given "Claude Code's own records under ~/.claude; this installer writes nothing there"
    check "the crawler's path" grep -qF "~/.local/bin/writfold-crawl" "$HOME_T/choose.log"
    check "the crawler's address" grep -qF "/v9.9.9/writfold-crawl-x86_64-linux-musl and its .sha256" "$HOME_T/choose.log"
    fresh; EXTRA_ENV=(CLAUDE_CONFIG_DIR="$HOME_T/cc"); run_tty 100
    check "CLAUDE_CONFIG_DIR: offered, and named" given "Claude Code's own records under ~/cc; this installer writes nothing there"
}

t_ticked() {
    fresh; tick plugin; run_tty 100
    is "plugin: exit" "$RC" 0
    is "plugin: exactly the two commands" "$(cat "$HOME_T/claude.log" 2>/dev/null)" "plugin marketplace add writfold-dev/writfold
plugin install writfold@writfold"
    check "plugin: the receipt" out_has "ticked by you"
    check "plugin: no crawler" [ ! -e "$PREFIX/writfold-crawl" ]
    check "plugin: nothing said of adding nothing" out_lacks "nothing optional"
    screen ticked-plugin
    fresh; tick crawl; run_tty 100
    is "crawl: exit" "$RC" 0
    check "crawl: installed" [ -x "$PREFIX/writfold-crawl" ]
    is "crawl: claude not called" "$(claude_calls)" 0
    check "crawl: no leftovers" no_leftovers
    screen ticked-crawl
    # The rows' order, not the answer's.
    fresh; tick crawl plugin; run_tty 100
    is "both: exit" "$RC" 0
    check "both: the crawler" [ -x "$PREFIX/writfold-crawl" ]
    is "both: two commands" "$(claude_calls)" 2
    check "both: the plugin first" bash -c 'grep -n "Claude Code plugin\|writfold-crawl " "$1" | head -n 1 | grep -q plugin' _ "$OUT"
    screen ticked-both
}

t_ticked_fails() {
    fresh; PATH_T="$WORK/claude-fail:$WORK/net-curl:$WORK/bin-all"; tick plugin crawl; run_tty 100
    check "claude fails: non-zero" [ "$RC" != 0 ]
    check "claude fails: Writfold stays" [ -x "$PREFIX/writfold" ]
    check "claude fails: says why" out_has "Error: no such marketplace"
    check "claude fails: the crawler all the same" [ -x "$PREFIX/writfold-crawl" ]
    fresh; tick crawl; run_tty 100 --version 7.7.7
    is "crawler mismatch: exit" "$RC" 1
    check "crawler mismatch: not installed" [ ! -e "$PREFIX/writfold-crawl" ]
    check "crawler mismatch: the two files stay" [ -x "$PREFIX/writfold" -a -x "$PREFIX/writfold-agent" ]
    check "crawler mismatch: says both" out_has "Writfold is installed, and the crawler was not added"
    check "crawler mismatch: never says nothing was installed" out_lacks "nothing was installed"
    check "crawler mismatch: no leftovers" no_leftovers
    screen ticked-crawl-mismatch
}

t_answer_not_offered() {
    fresh; PATH_T="$WORK/net-curl:$WORK/bin-all"; tick plugin path crawl; run_tty 100
    is "exit" "$RC" 0
    check "says it is ignored" out_has "the list answered 'plugin', which was not offered; ignored"
    check "what was offered is done" [ -x "$PREFIX/writfold-crawl" ]
}

t_list_not_drawn() {
    fresh; choose_exit 2; tick plugin; run_tty 100
    is "exit 2: exit" "$RC" 0
    is "exit 2: nothing done" "$(claude_calls)" 0
    check "exit 2: names both" out_has "the Claude Code plugin (--plugin)"
    check "exit 2: and the crawler" out_has "the crawler (--crawl)"
    screen list-not-drawn
    fresh; choose_exit 130; tick plugin; run_tty 100
    is "exit 130: exit" "$RC" 130
    check "exit 130: says so" out_has "stopped by you · Writfold is installed · nothing optional was added"
    check "exit 130: Writfold stays" [ -x "$PREFIX/writfold" -a -x "$PREFIX/writfold-agent" ]
    is "exit 130: claude not called" "$(claude_calls)" 0
    screen list-stopped
}

t_same_rows() {
    fresh; PATH_T="$WORK/net-curl:$WORK/bin-all"; run --yes
    python3 -I "$TERMINAL" show "$OUT" | sed "s|$ROOM|R|g" >"$WORK/plain.$SH_ID"
    fresh; PATH_T="$WORK/net-curl:$WORK/bin-all"; run_tty 80 --yes
    is "tty exit" "$RC" 0
    check "a terminal shows the rows a pipe gets" cmp -s "$WORK/plain.$SH_ID" <(python3 -I "$TERMINAL" show "$OUT" | sed "s|$ROOM|R|g")
}

t_colour() {
    fresh; EXTRA_ENV=(NO_COLOR=1); run_tty 100 --no-plugin
    check "NO_COLOR: no escape" no_escape
    screen fresh-no-color
    fresh; EXTRA_ENV=(TERM=dumb); run_tty 100
    is "dumb: exit" "$RC" 0
    check "dumb: no escape" no_escape
    check "dumb: no rewritten row" out_lacks "downloading"
    check "dumb: no list" not_asked
    check "dumb: says why" out_has "not asked, TERM is dumb"
    fresh; EXTRA_ENV=(COLORTERM=truecolor); run_tty 100 --no-plugin
    check "24-bit green" out_has "$ESC[22;38;2;93;187;116m"
    fresh; EXTRA_ENV=(LANG=C NO_COLOR=1); run --no-plugin
    is "C locale: exit" "$RC" 0
    check "C locale: ASCII only" [ -z "$(LC_ALL=C tr -d '\n -~' <"$OUT")" ]
    screen fresh-ascii
    fresh; EXTRA_ENV=(WRITFOLD_ASCII=1); run --dry-run
    check "WRITFOLD_ASCII: ASCII only" [ -z "$(LC_ALL=C tr -d '\n -~' <"$OUT")" ]
}

t_narrow() {
    fresh; HOME_T="$ROOM/home"; run_tty 60
    is "exit" "$RC" 0
    check "no row over 60 cells" [ "$(python3 -I "$TERMINAL" widest "$OUT")" -le 60 ]
    screen fresh-60
    fresh; run_tty 60 --dry-run
    check "dry run: no row over 60 cells" [ "$(python3 -I "$TERMINAL" widest "$OUT")" -le 60 ]
    fresh; SCRIPT="$WORK/badpin-writfold-agent.sh"; run_tty 60
    check "refusal: no row over 60 cells" [ "$(python3 -I "$TERMINAL" widest "$OUT")" -le 60 ]
    screen checksum-60
}

t_no_question() {
    fresh; run_tty 100 --yes
    is "--yes: exit" "$RC" 0
    check "--yes: no list" not_asked
    check "--yes: says why" out_has "not asked, --yes was given"
    is "--yes: claude not called" "$(claude_calls)" 0
    fresh; run_tty 100 --core
    check "--core: no list" not_asked
    check "--core: says why" out_has "not asked, Core alone"
    fresh; run_piped
    check "no terminal: no list" not_asked
    fresh; run_tty 100 --no-plugin --crawl
    check "nothing to offer: no list" not_asked
    check "nothing to offer: no row about it" out_lacks "not asked"
    fresh; run_tty 100 --no-plugin
    check "--no-plugin: the list has no plugin row" bash -c '! grep -qxF plugin "$1"' _ "$HOME_T/choose.log"
    check "--no-plugin: and has the crawler" given crawl
    # Output sent to a file, with a terminal present.
    fresh; environment
    python3 -I "$TERMINAL" run 100 "$ROOM/tty" -- "${ENVIRONMENT[@]}" sh -c 'exec "$@" >"$0"' "$OUT" "$SH_PATH" "$SCRIPT"
    is "output to a file: exit" "$?" 0
    check "output to a file: no list" not_asked
    check "output to a file: no escape" no_escape
    fresh; PATH_T="$WORK/net-curl:$WORK/bin-all"; run_tty 100
    check "no claude: no plugin row" bash -c '! grep -qxF plugin "$1"' _ "$HOME_T/choose.log"
    fresh; old_install 9.9.8 writfold writfold-agent; run_tty 100
    check "update: no list" not_asked
}

t_plugin_flag() {
    fresh; run --plugin
    is "exit" "$RC" 0
    is "two commands" "$(claude_calls)" 2
    check "claude's own words stay out of the screen" out_lacks "claude says hello"
    screen plugin
    fresh; PATH_T="$WORK/claude-fail:$WORK/net-curl:$WORK/bin-all"; run --plugin
    check "failure: non-zero" [ "$RC" != 0 ]
    check "failure: installed all the same" [ -x "$PREFIX/writfold" -a -x "$PREFIX/writfold-agent" ]
    check "failure: says so" out_has "not added: \`claude plugin install\` failed"
    check "failure: shows claude's error" out_has "Error: no such marketplace"
    check "failure: still ends with the next step" out_has "is installed"
    screen plugin-failed
    fresh; PATH_T="$WORK/net-curl:$WORK/bin-all"; run --plugin
    check "no claude: the step is refused" [ "$RC" != 0 ]
    check "no claude: installed" [ -x "$PREFIX/writfold" ]
    check "no claude: says why" out_has "the claude command is not on PATH"
    check "no claude: gives the commands" out_has "claude plugin install writfold@writfold"
}

t_core() {
    fresh; run --core
    is "exit" "$RC" 0
    check "writfold" [ -x "$PREFIX/writfold" ]
    check "no agent" [ ! -e "$PREFIX/writfold-agent" ]
    check "no request for the agent" [ -z "$(my_requests | grep agent)" ]
    screen core
    fresh; EXTRA_ENV=(WRITFOLD_CORE=1); run
    check "WRITFOLD_CORE=1" [ -x "$PREFIX/writfold" -a ! -e "$PREFIX/writfold-agent" ]
}

t_old_word() {
    fresh; run
    sed "s|$ROOM|R|g; s|$ID|I|g" "$OUT" >"$ROOM.plain"; local plain="$ROOM.plain"
    fresh; run --agent
    is "--agent: exit" "$RC" 0
    check "--agent: both" [ -x "$PREFIX/writfold" -a -x "$PREFIX/writfold-agent" ]
    is "--agent: one row" "$(grep -c 'no longer needed' "$OUT")" 1
    check "--agent: otherwise the same screen" cmp -s "$plain" <(sed '/no longer needed/{N;d;}' "$OUT" | sed "s|$ROOM|R|g; s|$ID|I|g")
    screen old-word
    fresh; EXTRA_ENV=(WRITFOLD_AGENT=1); run
    check "WRITFOLD_AGENT=1: both" [ -x "$PREFIX/writfold-agent" ]
    check "WRITFOLD_AGENT=1: the row" out_has "WRITFOLD_AGENT is no longer needed"
    fresh; run --agent --core
    is "--agent --core: exit" "$RC" 1
    check "--agent --core: nothing written" nothing_written
    check "--agent --core: nothing requested" [ -z "$(my_requests)" ]
    one_next "--agent --core"
    screen refuse-agent-core
}

t_update() {
    fresh; old_install 9.9.8 writfold writfold-agent writfold-crawl; run
    is "three: exit" "$RC" 0
    for name in $NAMES; do is "$name updated" "$(version_at "$name")" "$name 9.9.9"; done
    check "no leftovers" no_leftovers
    screen update
    fresh; old_install 9.9.8 writfold; run
    check "the agent is added" [ -x "$PREFIX/writfold-agent" ]
    check "the crawler is not" [ ! -e "$PREFIX/writfold-crawl" ]
    screen update-adds-agent
    fresh; old_install 9.9.8 writfold; run --core
    check "--core adds no agent" [ ! -e "$PREFIX/writfold-agent" ]
    fresh; old_install 9.9.8 writfold writfold-agent; run --core
    is "--core updates the agent that is there" "$(version_at writfold-agent)" "writfold-agent 9.9.9"
    fresh; old_install 9.9.8 writfold writfold-agent; run_tty 100
    is "on a terminal: exit" "$RC" 0
    check "on a terminal: asks nothing" out_lacks "[y/N]"
    is "on a terminal: claude not called" "$(claude_calls)" 0
    screen update-tty
}

t_current() {
    fresh; old_install 9.9.9 writfold writfold-agent; PATH_T="$PREFIX:$PATH_T"
    local inode; inode="$(stat -c %i "$PREFIX/writfold")"
    run
    is "exit" "$RC" 0
    check "no request" [ -z "$(my_requests)" ]
    is "not rewritten" "$(stat -c %i "$PREFIX/writfold")" "$inode"
    screen current
    run --dry-run
    check "dry run: no request" [ -z "$(my_requests)" ]
    screen current-dry-run
    run --plugin
    is "--plugin still adds it" "$(claude_calls)" 2
    check "--plugin: still no request" [ -z "$(my_requests)" ]
    # A file that differs, or is missing, is fetched; the same one is left.
    rm "$PREFIX/writfold-agent"; run
    is "one missing: writfold left as it is" "$(stat -c %i "$PREFIX/writfold")" "$inode"
    check "one missing: put back" [ -x "$PREFIX/writfold-agent" ]
}

# The sizes are the release's: shown, checked against each download, and the
# space for them is looked at before the first request.
t_sizes() {
    fresh
    sed -e 's/^WRITFOLD_DEFAULT_SIZE=.*/WRITFOLD_DEFAULT_SIZE="11869040"/' \
        -e 's/^WRITFOLD_DEFAULT_AGENT_SIZE=.*/WRITFOLD_DEFAULT_AGENT_SIZE="104857600"/' "$INSTALLER" >"$ROOM/sized.sh"
    SCRIPT="$ROOM/sized.sh"; run --dry-run
    check "11869040 bytes reads 11.3 MiB, right-aligned" out_has "writfold          11.3 MiB  "
    check "under a wider one" out_has "writfold-agent   100.0 MiB  "
    fresh; run --dry-run --version 9.9.8
    check "another version: no size column" out_lacks " MiB"
    check "another version: says why" out_has "carries the checksums of 9.9.9"

    # One byte short of the stamp: refused by length, not hashed.
    fresh; sed 's/^WRITFOLD_DEFAULT_AGENT_SIZE=.*/WRITFOLD_DEFAULT_AGENT_SIZE="1709001"/' "$INSTALLER" >"$ROOM/long.sh"
    tool "$ROOM/bin" sha256sum "echo \"\$1\" >>\"\$HOME/hashed.log\"; exec $(command -v sha256sum) \"\$@\""
    PATH_T="$ROOM/bin:$PATH_T"; SCRIPT="$ROOM/long.sh"; run
    is "wrong length: exit" "$RC" 1
    check "wrong length: says both" out_has "expected 1709001 bytes, received 1709000"
    check "wrong length: nothing installed" [ ! -e "$HOME_T/.local" ]
    check "wrong length: not hashed" bash -c '! grep -q "/writfold-agent\$" "$1"' _ "$HOME_T/hashed.log"
    one_next "wrong length"
    screen refuse-length

    fresh; tool "$ROOM/bin" df 'echo "Filesystem 1024-blocks Used Available Capacity Mounted on"; echo "/dev/sda1 1000000 998976 1024 100% /"'
    PATH_T="$ROOM/bin:$PATH_T"; run
    is "no space: exit" "$RC" 1
    check "no space: no request" [ -z "$(my_requests)" ]
    check "no space: nothing written" nothing_written
    one_next "no space"
    screen refuse-no-space

    # The temporary folder has room and the install folder's disk has none.
    fresh; tool "$ROOM/bin" df 'echo header; case "$2" in "$TMPDIR") echo "tmpfs 9000000 0 9000000 0% /t" ;; *) echo "/dev/sdb1 1000 0 1000 0% /h" ;; esac'
    PATH_T="$ROOM/bin:$PATH_T"; run
    check "no space there: names the folder" out_has "not enough space in ~/.local/bin"
    check "no space there: names --prefix" out_has "--prefix DIR"
    check "no space there: no request" [ -z "$(my_requests)" ]

    fresh; tool "$ROOM/bin" df 'exit 1'; PATH_T="$ROOM/bin:$PATH_T"; run
    is "df cannot say: installs" "$RC" 0
}

t_crawl() {
    fresh; run --crawl
    is "exit" "$RC" 0
    check "three files" [ -x "$PREFIX/writfold" -a -x "$PREFIX/writfold-agent" -a -x "$PREFIX/writfold-crawl" ]
    screen crawl
    fresh; EXTRA_ENV=(WRITFOLD_CRAWL=1); run --core
    check "WRITFOLD_CRAWL=1 with --core" [ -x "$PREFIX/writfold-crawl" -a ! -e "$PREFIX/writfold-agent" ]
}

# refused_as_it_was VERSION_OR_SCRIPT WHAT: with an older install present,
# nothing of it changes.
unchanged() { [ "$(state_of)" = "$before" ]; }

t_checksum() {
    local v name
    for pair in 6.6.1:writfold 6.6.2:writfold-agent 6.6.3:writfold-crawl; do
        v="${pair%:*}"; name="${pair#*:}"
        fresh; old_install 9.9.8 writfold writfold-agent writfold-crawl; before="$(state_of | grep -v '^out$')"
        run --version "$v"
        is "$name .sha256: exit" "$RC" 1
        check "$name .sha256: says which" out_has "not installed: $name is not the file"
        check "$name .sha256: folder unchanged" unchanged
        one_next "$name .sha256"
        fresh; SCRIPT="$WORK/badpin-$name.sh"; run --crawl
        is "$name pin: exit" "$RC" 1
        check "$name pin: nothing installed" [ ! -e "$HOME_T/.local" ]
        check "$name pin: no leftovers" no_leftovers
        one_next "$name pin"
        [ "$name" != writfold-agent ] || screen checksum
    done
}

t_not_run() {
    fresh; old_install 9.9.8 writfold writfold-agent; before="$(state_of)"
    run --version 3.3.3
    is "exit" "$RC" 1
    check "says so" out_has "writfold-agent does not run here"
    check "folder unchanged" unchanged
    one_next "not run"
    screen refuse-does-not-run
}

t_download() {
    fresh; run --version 1.2.3
    is "no release: exit" "$RC" 1
    check "no release: nothing installed" [ ! -e "$HOME_T/.local" ]
    one_next "no release"
    screen refuse-no-release
    fresh; run --version 8.8.8
    is "no agent asset: exit" "$RC" 1
    check "no agent asset: names --core" out_has "-s -- --core --version 8.8.8"
    check "no agent asset: nothing installed" [ ! -e "$HOME_T/.local" ]
    screen refuse-no-agent
    fresh; old_install 9.9.8 writfold; before="$(state_of)"
    tool "$ROOM/bin" curl 'echo "curl: (6) Could not resolve host: github.com" >&2; exit 6'; PATH_T="$ROOM/bin:$PATH_T"; run
    is "network: exit" "$RC" 1
    check "network: folder unchanged but for nothing" [ "$(state_of | grep -v '/bin/curl')" = "$before" ]
    one_next "network"
    screen refuse-network
    fresh; PATH_T="$WORK/net-wget:$WORK/bin-wget"; run --version 1.2.3
    check "wget 404" out_has "there is no release v1.2.3"
}

t_disk_full() {
    fresh; tool "$ROOM/bin" curl 'echo "curl: (23) Failure writing output to destination" >&2; exit 23'; PATH_T="$ROOM/bin:$PATH_T"; run
    is "while downloading: exit" "$RC" 1
    check "while downloading: says so" out_has "a download could not be written"
    check "while downloading: nothing installed" [ ! -e "$HOME_T/.local" ]
    one_next "download"
    # The staged file is /dev/full: every write to it fails as a full disk does.
    fresh; tool "$ROOM/bin" mktemp "case \"\$1\" in */.writfold-install.*) f=\"\${1%XXXXXX}full\"; $(command -v ln) -s /dev/full \"\$f\" && echo \"\$f\" ;; *) exec $(command -v mktemp) \"\$@\" ;; esac"
    PATH_T="$ROOM/bin:$PATH_T"; run
    is "while staging: exit" "$RC" 1
    check "while staging: says so" out_has "is the disk full?"
    check "while staging: folder gone again" [ ! -e "$HOME_T/.local" ]
    check "while staging: temporary folder removed" [ -z "$(ls -A "$TMP_T")" ]
    one_next "staging"
    screen refuse-disk-full
}

t_folder() {
    if [ "$(id -u)" != 0 ]; then
        fresh; mkdir -p "$HOME_T/ro"; chmod 555 "$HOME_T/ro"; run --prefix "$HOME_T/ro"
        is "read-only: exit" "$RC" 1
        check "read-only: mentions no sudo" out_has "never uses sudo"
        check "read-only: nothing fetched" [ -z "$(my_requests)" ]
        one_next "read-only"
        screen refuse-read-only
    fi
    fresh; : >"$HOME_T/f"; run --prefix "$HOME_T/f"
    check "a file: refused" out_has "exists and is not a folder"
    fresh; mkdir -p "$PREFIX/writfold-agent"; run
    check "a folder in the way: refused" out_has "is a folder"
    check "a folder in the way: nothing fetched" [ -z "$(my_requests)" ]
}

t_system() {
    local which
    for which in arm mac win; do
        fresh; PATH_T="$WORK/uname-$which:$PATH_T"; run
        is "$which: exit" "$RC" 1
        check "$which: nothing written" nothing_written
        one_next "$which"
        [ "$which" != mac ] || screen refuse-unsupported
    done
    fresh; PATH_T="$WORK/net-curl:$WORK/bin-nohash"; run
    check "no hasher: refused" [ "$RC" = 1 ]
    check "no hasher: nothing written" nothing_written
    screen refuse-no-hasher
    fresh; PATH_T="$WORK/bin-nofetch"; run
    check "no downloader: refused" [ "$RC" = 1 ]
    check "no downloader: nothing written" nothing_written
    screen refuse-no-downloader
    fresh; run --frobnicate
    check "unknown option: refused" [ "$RC" = 1 ]
    check "unknown option: nothing written" nothing_written
    one_next "unknown option"
    screen refuse-option
    fresh; run --version '../../etc'
    check "bad version: refused" [ "$RC" = 1 ]
    check "bad version: nothing written" nothing_written
    one_next "bad version"
}

t_root() {
    fresh; tool "$ROOM/bin" id 'echo 0'; PATH_T="$ROOM/bin:$PATH_T"; run
    is "exit" "$RC" 0
    check "says for root alone" out_has "for root alone"
    check "and not for you" out_lacks "without sudo"
}

t_dry_run() {
    fresh; run --dry-run --crawl --plugin
    is "exit" "$RC" 0
    check "nothing written" nothing_written
    check "no request" [ -z "$(my_requests)" ]
    is "claude not called" "$(claude_calls)" 0
    screen dry-run
    cp "$OUT" "$ROOM/plan"
    run --crawl --plugin
    local seen
    for seen in $(my_requests); do
        check "the dry run names the address of $seen" grep -qF "$(basename "${seen%.sha256}") and its .sha256" "$ROOM/plan"
    done
    for seen in "$PREFIX"/*; do
        check "the dry run names $seen" grep -qF "~/.local/bin/$(basename "$seen")  new" "$ROOM/plan"
    done
    is "nothing else in home but the fake claude's log" "$(cd "$HOME_T" && find . -type f | sort | tr '\n' ' ')" \
        "./.local/bin/writfold ./.local/bin/writfold-agent ./.local/bin/writfold-crawl ./claude.log "
    fresh; before="$(state_of)"; run_tty 100 --dry-run
    check "on a terminal: names the offer" out_has "each only if you tick it"
    check "on a terminal: names the crawler's file" out_has "writfold-crawl-x86_64-linux-musl"
    check "on a terminal: no list" not_asked
}

# The fake tool presses Ctrl+C (the whole process group gets it) at its step.
t_interrupt() {
    local stage_name
    fresh; tool "$ROOM/bin" curl 'kill -INT 0; sleep 1'; PATH_T="$ROOM/bin:$PATH_T"; run
    is "download: exit" "$RC" 130
    check "download: nothing installed" [ ! -e "$HOME_T/.local" ]
    check "download: temporary folder removed" [ -z "$(ls -A "$TMP_T")" ]
    screen stopped
    fresh; tool "$ROOM/bin" curl 'kill -TERM 0; sleep 1'; PATH_T="$ROOM/bin:$PATH_T"; run
    is "TERM: exit" "$RC" 143
    fresh; tool "$ROOM/bin" curl 'kill -HUP 0; sleep 1'; PATH_T="$ROOM/bin:$PATH_T"; run
    is "HUP: exit" "$RC" 143
    for stage_name in sha256sum chmod; do
        fresh; old_install 9.9.8 writfold writfold-agent
        tool "$ROOM/bin" "$stage_name" "case \"\$*\" in *agent*|*.writfold-install.*) kill -INT 0; sleep 1 ;; esac; exec $(command -v "$stage_name") \"\$@\""
        PATH_T="$ROOM/bin:$PATH_T"; run
        is "$stage_name: exit" "$RC" 130
        is "$stage_name: old writfold" "$(version_at writfold)" "writfold 9.9.8"
        is "$stage_name: old agent" "$(version_at writfold-agent)" "writfold-agent 9.9.8"
        check "$stage_name: no leftovers" no_leftovers
    done
    # During the renames: held until both are done.
    fresh; old_install 9.9.8 writfold writfold-agent
    tool "$ROOM/bin" mv "kill -INT 0; exec $(command -v mv) \"\$@\""; PATH_T="$ROOM/bin:$PATH_T"; run
    is "rename: exit" "$RC" 130
    is "rename: new writfold" "$(version_at writfold)" "writfold 9.9.9"
    is "rename: new agent" "$(version_at writfold-agent)" "writfold-agent 9.9.9"
    check "rename: the receipt, then the stop" out_has "stopped by you · Writfold is installed"
    check "rename: no leftovers" no_leftovers
    screen stopped-renaming
    fresh; tool "$ROOM/bin" claude 'kill -INT 0; sleep 1'; PATH_T="$ROOM/bin:$PATH_T"; run --plugin
    is "plugin: exit" "$RC" 130
    check "plugin: installed" [ -x "$PREFIX/writfold" ]
    check "plugin: gives the commands" out_has "claude plugin install writfold@writfold"
}

t_tools() {
    fresh; PATH_T="$WORK/net-wget:$WORK/bin-wget"; run
    is "wget: exit" "$RC" 0
    check "wget: installed" [ -x "$PREFIX/writfold-agent" ]
    fresh; PATH_T="$WORK/net-curl:$WORK/bin-shasum"; run
    is "shasum: exit" "$RC" 0
    check "shasum: installed" [ -x "$PREFIX/writfold-agent" ]
    fresh; PATH_T="$WORK/net-wget:$WORK/bin-wget"; run --version 6.6.1
    check "wget mismatch: refused, nothing installed" [ "$RC" = 1 -a ! -e "$HOME_T/.local" ]
}

t_options() {
    fresh; run --prefix "$HOME_T/opt/tools"
    check "--prefix: installed there" [ -x "$HOME_T/opt/tools/writfold" -a ! -e "$HOME_T/.local" ]
    fresh; EXTRA_ENV=(WRITFOLD_INSTALL_DIR="$HOME_T/envdir" WRITFOLD_VERSION=v9.9.8); run
    is "the environment" "$("$HOME_T/envdir/writfold" --version 2>/dev/null)" "writfold 9.9.8"
    check "another version is checked against its own files only" out_has "checked against its"
    fresh; EXTRA_ENV=(WRITFOLD_DOWNLOAD_BASE="http://127.0.0.1:$PORT/$ID"); run
    is "a mirror: exit" "$RC" 0
    check "a mirror is named" out_has "127.0.0.1:$PORT/$ID"
    check "and called out" out_has "it is not HTTPS"
    fresh; run --help
    is "help: exit" "$RC" 0
    check "help: the one command first" [ "$(grep -n 'curl -fsSL https://writfold.dev/install.sh | sh$' "$OUT" | cut -d: -f1)" = 3 ]
    check "help: --agent under Still taken" grep -q '^  --agent ' <(sed -n '/^Still taken:/,/^$/p' "$OUT")
    check "help: nothing written" nothing_written
}

# A download cut short runs nothing: every twentieth line, and each of the
# last five, and every byte prefix of the last line.
t_cut_short() {
    fresh
    local total last_len n cut="$ROOM/cut.sh" all="$ROOM/all" ran=0
    total="$(wc -l <"$INSTALLER")"
    last_len="$(tail -n 1 "$INSTALLER" | wc -c)"
    : >"$all"
    for n in $(seq 20 20 $((total - 6))) $(seq $((total - 5)) $((total - 1))); do
        head -n "$n" "$INSTALLER" >"$cut"
        SCRIPT="$cut"; run_piped --plugin; cat "$OUT" >>"$all"; ran=$((ran + 1))
    done
    for n in $(seq 2 "$last_len"); do # n=1 would drop only the final newline
        head -c "-$n" "$INSTALLER" >"$cut"
        SCRIPT="$cut"; run_piped --plugin; cat "$OUT" >>"$all"; ran=$((ran + 1))
    done
    OUT="$all"
    check "$ran cuts: nothing written" nothing_written
    check "cut: no request" [ -z "$(my_requests)" ]
    is "cut: claude not called" "$(claude_calls)" 0
    check "cut: no screen" out_lacks "Writfold 9"
    fresh; head -c -1 "$INSTALLER" >"$ROOM/cut.sh"; SCRIPT="$ROOM/cut.sh"; run_piped
    check "no final newline: installs" [ -x "$PREFIX/writfold" ]
}

# ---- Static checks ----------------------------------------------------------

steps_are_in_main() {
    local step body
    body="$(sed -n '/^main() {$/,/^}$/p' "$SRC")"
    [ "$(grep -c '^#  *[0-9]*\. [a-z_]*  ' "$SRC")" -ge 8 ] || return 1
    for step in $(sed -n 's/^#  *[0-9]*\. \([a-z_]*\)  .*/\1/p' "$SRC"); do
        grep -qE "^ *$step( |$)" <<<"$body" || { echo "not in main: $step" >&2; return 1; }
    done
}

t_static() {
    local key
    OUT=/nonexistent
    check "dash -n" dash -n "$SRC"
    check "bash -n" bash -n "$SRC"
    check "no sudo invocation in the script" bash -c '! grep -nE "(^|[;&|[:space:]])sudo[[:space:]]+[a-z-]" "$1" | grep -v "^[0-9]*:#" | grep -v "without sudo\|uses sudo"' _ "$SRC"
    check "reads no key: nothing is read from the terminal" bash -c '! grep -v "^ *#" "$1" | grep -E "read [^|]*</dev/tty"' _ "$SRC"
    check "no terminal mode: stty is only asked the size" bash -c '! grep -v "^ *#" "$1" | grep -E "stty" | grep -v "stty size </dev/tty"' _ "$SRC"
    check "last line is the guarded call" [ "$(tail -n 1 "$SRC")" = '{ main "$@"; }' ]
    check "the header's steps are in main" steps_are_in_main
    check "stamping changes exactly the seven release lines" [ "$(diff "$SRC" "$INSTALLER" | grep -c '^>')" = 7 ]
    for key in SIZE AGENT_SIZE CRAWL_SIZE; do
        check "the $key in the source" grep -q "^WRITFOLD_DEFAULT_$key=\"[1-9][0-9]*\"\$" "$SRC"
    done
    for key in SHA256 AGENT_SHA256 CRAWL_SHA256; do
        check "the $key pin in the source" grep -q "^WRITFOLD_DEFAULT_$key=\"[0-9a-f]\{64\}\"\$" "$SRC"
    done
    if command -v shellcheck >/dev/null 2>&1; then
        check "shellcheck -s sh" shellcheck -s sh "$SRC"
    else
        echo "note: shellcheck is not installed; skipped" >&2
    fi
    if command -v checkbashisms >/dev/null 2>&1; then
        check "checkbashisms" checkbashisms "$SRC"
    fi
}

# ---- Run them side by side ---------------------------------------------------

TESTS="${ONLY:-$(declare -F | awk '$3 ~ /^t_/ && $3 != "t_static" && $3 != "t_tty" { print $3 }')}"
JOBS="${JOBS:-$(nproc 2>/dev/null || echo 4)}"
[ "$JOBS" -le 12 ] || JOBS=12
[ "${UPDATE_EXPECTED:-}" != 1 ] || { mkdir -p "$EXPECTED"; SHELLS="${SHELLS:-dash}"; }
mkdir -p "$WORK/r" "$WORK/logs"

one() { # one SHELL_ID SHELL_NAME SHELL_PATH TEST
    SH_ID="$1" SH_NAME="$2" SH_PATH="$3" NAME="$4"
    LOG="$WORK/logs/$SH_ID.$NAME"
    : >"$LOG"
    "$NAME"
}

(one static static /bin/sh t_static)
ids=()
for SH_NAME in ${SHELLS:-dash bash bash-posix busybox}; do
    case "$SH_NAME" in
        bash-posix)
            printf '#!/bin/sh\nexec %s --posix "$@"\n' "$(command -v bash)" >"$WORK/bash-posix"
            chmod 755 "$WORK/bash-posix"; path="$WORK/bash-posix" ;;
        busybox)
            command -v busybox >/dev/null 2>&1 || { echo "note: busybox is not installed; skipped"; continue; }
            printf '#!/bin/sh\nexec %s sh "$@"\n' "$(command -v busybox)" >"$WORK/busybox-sh"
            chmod 755 "$WORK/busybox-sh"; path="$WORK/busybox-sh" ;;
        *) path="$(command -v "$SH_NAME")" ;;
    esac
    ids+=("$SH_NAME")
    for test in $TESTS; do
        while [ "$(jobs -rp | wc -l)" -gt "$JOBS" ]; do wait -n; done
        (one "$SH_NAME" "$SH_NAME" "$path" "$test") &
    done
done
while [ "$(jobs -rp | wc -l)" -gt 1 ]; do wait -n; done # all but the server

total_fail=0 total_pass=0
for id in static "${ids[@]}"; do
    pass="$(cat "$WORK/logs/$id".* | grep -c '^P$')"
    fail="$(cat "$WORK/logs/$id".* | grep -c '^F ')"
    cat "$WORK/logs/$id".* | grep -v '^P$'
    printf '%-13s %d passed, %d failed\n' "$id" "$pass" "$fail"
    total_pass=$((total_pass + pass)) total_fail=$((total_fail + fail))
done
printf 'total         %d passed, %d failed\n' "$total_pass" "$total_fail"
[ "$total_fail" = 0 ]
