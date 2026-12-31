#!/usr/bin/env bash
# Offline tests for install.sh. Serves fake releases from a loopback HTTP
# server and runs the installer in an emptied environment: its own HOME,
# XDG_* folders and TMPDIR, a PATH of symlinked tools, a fake `claude` and a
# fake `writfold-agent choose` that log their arguments outside HOME. Nothing
# here touches the real ~/.claude or ~/.local/bin.
#
#   bash scripts/test_install.sh                    # every shell found: dash, bash, bash --posix, busybox
#   SHELLS=dash ONLY=t_current bash scripts/test_install.sh
#   UPDATE_EXPECTED=1 SHELLS=dash bash scripts/test_install.sh   # rewrite scripts/install_tests/expected/
#   TEST_SRC=/path/to/mutant.sh SHELLS=dash ONLY=... bash scripts/test_install.sh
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
SRC="${TEST_SRC:-$HERE/../install.sh}"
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
# Each test runs beside the others and appends one line per check to its log.
# Checks whose description starts with "L<N>:" or "L<N> " are also counted
# under RFC Law L<N> in the final summary.

law_tag() {
    case "$1" in
        L[1-9]:*|L[1-9]" "*) printf '%s' "${1%%[: ]*}" ;;
        L1[0-5]:*|L1[0-5]" "*) printf '%s' "${1%%[: ]*}" ;;
    esac
}
ok() {
    local tag=""
    [ $# -eq 0 ] || tag="$(law_tag "$1")"
    if [ -n "$tag" ]; then
        printf 'P %s\n' "$tag" >>"$LOG"
    else
        echo P >>"$LOG"
    fi
}
bad() {
    local tag
    tag="$(law_tag "$1")"
    {
        if [ -n "$tag" ]; then
            printf 'F %s [%s %s] %s\n' "$tag" "$SH_NAME" "$NAME" "$*"
        else
            printf 'F - [%s %s] %s\n' "$SH_NAME" "$NAME" "$*"
        fi
        [ ! -f "${OUT:-}" ] || sed 's/^/    | /' "$OUT" | head -n 60
    } >>"$LOG"
}
check() { # check DESCRIPTION COMMAND...
    local what="$1"; shift
    if "$@"; then ok "$what"; else bad "$what"; fi
}
is() { check "$1: '$2' is '$3'" [ "$2" = "$3" ]; }
out_has() { grep -qF -- "$1" "$OUT"; }
out_flat_has() { tr '\n' ' ' <"$OUT" | tr -s ' ' | grep -qF -- "$1"; }
out_lacks() { ! grep -qF -- "$1" "$OUT"; }
claude_calls() { if [ -f "$ROOM/claude.log" ]; then wc -l <"$ROOM/claude.log" | tr -d ' '; else echo 0; fi; }
choose_calls() { if [ -f "$ROOM/choose.log" ]; then wc -l <"$ROOM/choose.log" | tr -d ' '; else echo 0; fi; }
# This test's own requests: every release version it fetched is asked of a
# base address of its own.
my_requests() { grep -o "\"GET /$ID/[^ ]*" "$WORK/http.log" | sed "s|\"GET /$ID/||"; }
sum_of() { sha256sum "$1" | cut -d' ' -f1; }
size_of_file() { wc -c <"$1" | tr -d ' '; }
# Names and bytes of everything under the home folder and the temporary one.
state_of() { (cd "$ROOM" && find home tmp -type f -exec sha256sum {} + 2>/dev/null | sort; cd "$ROOM" && find home tmp | sort); }
# Dot files directly in HOME (for L6).
dotfiles_of() { (cd "$HOME_T" && find . -maxdepth 1 -name '.*' -type f -exec sha256sum {} + 2>/dev/null | sort); }
nothing_written() { [ ! -e "$HOME_T/.local" ] && [ -z "$(ls -A "$TMP_T")" ] && [ ! -e "$HOME_T/.claude" ]; }
no_leftovers() {
    [ -z "$(ls -A "$TMP_T")" ] && [ -z "$(ls -A "$PREFIX" 2>/dev/null | grep -vxE 'writfold(-agent|-crawl)?')" ]
}
one_next() { is "$1: one next: row" "$(grep -c 'next:' "$OUT")" 1; }
# L2: every Writfold binary present in $PREFIX reports the same version.
one_release() {
    local v="" cur="" name
    for name in writfold writfold-agent writfold-crawl; do
        [ -x "$PREFIX/$name" ] || continue
        cur="$("$PREFIX/$name" --version 2>/dev/null | awk 'NR == 1 { print $2 }')"
        [ -n "$cur" ] || return 1
        if [ -z "$v" ]; then v="$cur"; elif [ "$cur" != "$v" ]; then return 1; fi
    done
    return 0
}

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
publish() { # publish VERSION NAME BODY
    local d="$WORK/www/v$1" a
    a="$(asset "$2")"
    mkdir -p "$d"
    printf '#!/bin/sh\n%s\n' "$3" >"$d/$a"
    printf '%s  %s\n' "$(sum_of "$d/$a")" "$a" >"$d/$a.sha256"
}
# Fake agent that handles both --version and `choose` (logging args to TEST_LOGS).
agent_body() {
    cat <<EOF
case "\${1:-}" in
    choose)
        shift
        printf '%s\n' "\$*" >>"\${TEST_LOGS}/choose.log"
        for a in "\$@"; do printf '%s\n' "\$a" >>"\${TEST_LOGS}/choose.argv"; done
        if [ -n "\${FAKE_CHOOSE_OUT:-}" ]; then printf '%b' "\$FAKE_CHOOSE_OUT"; fi
        exit "\${FAKE_CHOOSE_RC:-0}" ;;
    *) echo "writfold-agent $1" ;;
esac
EOF
}
wrong_sum() { printf '%064d  %s\n' 0 "$(asset "$2")" >"$WORK/www/v$1/$(asset "$2").sha256"; }
for v in 9.9.9 9.9.8 6.6.1 6.6.2 6.6.3 3.3.3 8.8.8 7.7.7; do
    publish "$v" writfold "echo \"writfold $v\""
    publish "$v" writfold-agent "$(agent_body "$v")"
    publish "$v" writfold-crawl "echo \"writfold-crawl $v\""
done
wrong_sum 6.6.1 writfold; wrong_sum 6.6.2 writfold-agent; wrong_sum 6.6.3 writfold-crawl
publish 3.3.3 writfold-agent 'exit 1'
# Release 7.7.7: an older agent that does not have `choose` (exits 2).
publish 7.7.7 writfold-agent 'case "${1:-}" in choose) echo "error: unrecognized subcommand choose" >&2; exit 2 ;; *) echo "writfold-agent 7.7.7" ;; esac'
rm "$WORK/www/v8.8.8/$(asset writfold-agent)" "$WORK/www/v8.8.8/$(asset writfold-agent).sha256"

# Release 9.9.9 with a ~1.5 MiB writfold binary (for df 1 MiB free and slow progress).
publish_padded() { # publish_padded VERSION NAME BODY PAD_BYTES
    local d="$WORK/www/v$1" a
    a="$(asset "$2")"
    mkdir -p "$d"
    { printf '#!/bin/sh\n%s\nexit 0\n#' "$3"; dd if=/dev/zero bs=1 count="$4" 2>/dev/null | tr '\0' 'x'; printf '\n'; } >"$d/$a"
    printf '%s  %s\n' "$(sum_of "$d/$a")" "$a" >"$d/$a.sha256"
}
publish_padded 2.2.2 writfold 'echo "writfold 2.2.2"' 1600000
publish_padded 2.2.2 writfold-agent "$(agent_body 2.2.2)" 1600000
publish_padded 2.2.2 writfold-crawl 'echo "writfold-crawl 2.2.2"' 500000

# Release 5.5.5: writfold binary whose bytes differ in length from 9.9.9's stamped size,
# even though its .sha256 matches itself.
publish 5.5.5 writfold 'echo "writfold 9.9.9" # extra bytes to change file length'
publish 5.5.5 writfold-agent "$(agent_body 9.9.9)"
publish 5.5.5 writfold-crawl 'echo "writfold-crawl 9.9.9"'

sha_in() { cut -d' ' -f1 "$WORK/www/v$1/$(asset "$2").sha256"; }
len_in() { size_of_file "$WORK/www/v$1/$(asset "$2")"; }
NEW_SHA="$(sha_in 9.9.9 writfold)"
AGENT_SHA="$(sha_in 9.9.9 writfold-agent)"
CRAWL_SHA="$(sha_in 9.9.9 writfold-crawl)"
NEW_LEN="$(len_in 9.9.9 writfold)"
AGENT_LEN="$(len_in 9.9.9 writfold-agent)"
CRAWL_LEN="$(len_in 9.9.9 writfold-crawl)"

BIG_SHA="$(sha_in 2.2.2 writfold)"
BIG_AGENT_SHA="$(sha_in 2.2.2 writfold-agent)"
BIG_CRAWL_SHA="$(sha_in 2.2.2 writfold-crawl)"
BIG_LEN="$(len_in 2.2.2 writfold)"
BIG_AGENT_LEN="$(len_in 2.2.2 writfold-agent)"
BIG_CRAWL_LEN="$(len_in 2.2.2 writfold-crawl)"

# One server; `/<id>/v9.9.9/x` serves `v9.9.9/x`. `/<id>/slow/v...` streams
# non-.sha256 assets slowly in 5 chunks so the progress meter updates multiple times.
# `/<id>/badlen/v9.9.9/x` serves v5.5.5's asset (wrong byte length).
cat >"$WORK/serve.py" <<'PY'
import functools, http.server, os, re, sys, time

class Handler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if "/slow/" in self.path and not self.path.endswith(".sha256"):
            rel = re.sub(r"^/[^/]+/slow/", "", self.path)
            full = os.path.join(self.directory, rel)
            if not os.path.isfile(full):
                self.send_error(404)
                return
            data = open(full, "rb").read()
            self.send_response(200)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            step = max(1, len(data) // 5)
            for i in range(0, len(data), step):
                try:
                    self.wfile.write(data[i:i + step])
                    self.wfile.flush()
                except BrokenPipeError:
                    return
                time.sleep(0.16)
            return
        super().do_GET()

    def translate_path(self, path):
        if "/badlen/" in path:
            path = re.sub(r"^/[^/]+/badlen/v[^/]+/", "/v5.5.5/", path)
            return super().translate_path(path)
        path = re.sub(r"^/[^/]+/slow(?=/v)", "", path)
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

stamp() { # stamp VERSION SHA AGENT_SHA CRAWL_SHA SIZE AGENT_SIZE CRAWL_SIZE <install.sh >stamped
    sed -e "s/^WRITFOLD_DEFAULT_VERSION=.*/WRITFOLD_DEFAULT_VERSION=\"$1\"/" \
        -e "s/^WRITFOLD_DEFAULT_SHA256=.*/WRITFOLD_DEFAULT_SHA256=\"$2\"/" \
        -e "s/^WRITFOLD_DEFAULT_AGENT_SHA256=.*/WRITFOLD_DEFAULT_AGENT_SHA256=\"$3\"/" \
        -e "s/^WRITFOLD_DEFAULT_CRAWL_SHA256=.*/WRITFOLD_DEFAULT_CRAWL_SHA256=\"$4\"/" \
        -e "s/^WRITFOLD_DEFAULT_SIZE=.*/WRITFOLD_DEFAULT_SIZE=\"$5\"/" \
        -e "s/^WRITFOLD_DEFAULT_AGENT_SIZE=.*/WRITFOLD_DEFAULT_AGENT_SIZE=\"$6\"/" \
        -e "s/^WRITFOLD_DEFAULT_CRAWL_SIZE=.*/WRITFOLD_DEFAULT_CRAWL_SIZE=\"$7\"/"
}
INSTALLER="$WORK/install.sh"
stamp 9.9.9 "$NEW_SHA" "$AGENT_SHA" "$CRAWL_SHA" "$NEW_LEN" "$AGENT_LEN" "$CRAWL_LEN" <"$SRC" >"$INSTALLER"
BIG_INSTALLER="$WORK/install-big.sh"
stamp 2.2.2 "$BIG_SHA" "$BIG_AGENT_SHA" "$BIG_CRAWL_SHA" "$BIG_LEN" "$BIG_AGENT_LEN" "$BIG_CRAWL_LEN" <"$SRC" >"$BIG_INSTALLER"
# Realistic MiB display installer (11869040 -> 11.3 MiB, 17091789 -> 16.3 MiB, 3040870 -> 2.9 MiB).
MIB_INSTALLER="$WORK/install-mib.sh"
stamp 9.9.9 "$NEW_SHA" "$AGENT_SHA" "$CRAWL_SHA" 11869040 17091789 3040870 <"$SRC" >"$MIB_INSTALLER"

ONES="$(printf '%064d' 1)"
stamp 9.9.9 "$ONES" "$AGENT_SHA" "$CRAWL_SHA" "$NEW_LEN" "$AGENT_LEN" "$CRAWL_LEN" <"$SRC" >"$WORK/badpin-writfold.sh"
stamp 9.9.9 "$NEW_SHA" "$ONES" "$CRAWL_SHA" "$NEW_LEN" "$AGENT_LEN" "$CRAWL_LEN" <"$SRC" >"$WORK/badpin-writfold-agent.sh"
stamp 9.9.9 "$NEW_SHA" "$AGENT_SHA" "$ONES" "$NEW_LEN" "$AGENT_LEN" "$CRAWL_LEN" <"$SRC" >"$WORK/badpin-writfold-crawl.sh"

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
COMMON="sh cat awk sed tr tail chmod mv mkdir rmdir mktemp rm uname id grep env stty wc df stat ls sleep"
# shellcheck disable=SC2086
{
    mkbin "$WORK/bin-all" $COMMON curl wget sha256sum
    mkbin "$WORK/bin-wget" $COMMON wget sha256sum
    mkbin "$WORK/bin-shasum" $COMMON curl shasum perl
    mkbin "$WORK/bin-nohash" $COMMON curl
    mkbin "$WORK/bin-nofetch" $COMMON sha256sum
}
tool "$WORK/claude-ok" claude 'echo "$*" >>"$TEST_LOGS/claude.log"; echo "claude says hello"'
tool "$WORK/claude-fail" claude 'echo "$*" >>"$TEST_LOGS/claude.log"; echo "Error: no such marketplace" >&2; exit 1'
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
        PATH="$PATH_T" TMPDIR="$TMP_T" LANG=C.UTF-8 TERM=xterm SHELL=/bin/sh
        RELEASE="$RELEASE" TEST_LOGS="$ROOM" "${EXTRA_ENV[@]}")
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
    local cols="$1" typed=(); shift
    environment
    [ -z "${SEND:-}" ] || typed=(--send "$SEND" --after "${AFTER:-installed}")
    python3 -I "$TERMINAL" run "$cols" "$OUT" "${typed[@]}" -- \
        "${ENVIRONMENT[@]}" sh -c 'trap : INT; cat "$1" | { shift; "$@"; }' - "$SCRIPT" "$SH_PATH" -s -- "$@"
    RC=$?
}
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
no_bare_return() { python3 -c 'import sys; d=open(sys.argv[1],"rb").read().replace(b"\r\n",b"\n"); sys.exit(1 if b"\r" in d else 0)' "$OUT"; }

# ---- The tests -------------------------------------------------------------

t_fresh() {
    fresh; run_piped
    is "exit" "$RC" 0
    for name in writfold writfold-agent; do
        is "$name mode" "$(stat -c %a "$PREFIX/$name" 2>/dev/null)" 755
        is "$name bytes" "$(sum_of "$PREFIX/$name")" "$(sha_in 9.9.9 "$name")"
    done
    check "L2: one release after fresh install" one_release
    check "no crawler" [ ! -e "$PREFIX/writfold-crawl" ]
    check "no leftovers" no_leftovers
    is "L7: claude not called" "$(claude_calls)" 0
    is "L4: choose not called without terminal" "$(choose_calls)" 0
    check "L11: no escape without terminal" no_escape
    check "L11: no carriage return without terminal" no_return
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

t_sizes() {
    # 11869040 -> 11.3 MiB, right-aligned column in the plan.
    fresh; SCRIPT="$MIB_INSTALLER"; run --dry-run --crawl
    is "mib dry-run: exit" "$RC" 0
    check "11869040 bytes reads 11.3 MiB" out_has "11.3 MiB"
    check "17091789 bytes reads 16.3 MiB" out_has "16.3 MiB"
    check "3040870 bytes reads 2.9 MiB right-aligned" out_has "writfold-crawl    2.9 MiB"
    # Unpinned --version V omits size column and says checked against .sha256 only.
    fresh; run --version 9.9.8 --dry-run
    is "unpinned: exit" "$RC" 0
    check "unpinned: no MiB column" out_lacks "MiB"
    check "unpinned: checked against its own .sha256 files only" out_flat_has "checked against its own .sha256 files only"
    # Real install shows MiB sum in receipt (2.2.2 has ~3.1 MiB).
    fresh; SCRIPT="$BIG_INSTALLER"; run
    is "big install: exit" "$RC" 0
    check "receipt shows MiB sum" out_has "3.1 MiB"

    # Wrong length refused BEFORE hashing, nothing installed.
    fresh; old_install 9.9.8 writfold writfold-agent; local before; before="$(state_of)"
    tool "$ROOM/bin" sha256sum "echo \"\$*\" >>\"\$TEST_LOGS/sha.log\"; exec $(command -v sha256sum) \"\$@\""
    PATH_T="$ROOM/bin:$PATH_T"
    RELEASE="http://127.0.0.1:$PORT/$ID/badlen"
    run
    is "wrong length: exit" "$RC" 1
    check "L1: wrong length refused with wrong size" out_has "wrong size"
    check "wrong length names expected bytes" out_has "$NEW_LEN bytes"
    check "wrong length names received bytes" out_has "$(len_in 5.5.5 writfold) bytes"
    check "wrong length refused before hashing downloaded asset" \
        bash -c '! grep -q "writfold-install.*/writfold$" "$1" 2>/dev/null' _ "$ROOM/sha.log"
    check "L1: wrong length leaves folder unchanged" [ "$(state_of)" = "$before" ]
    check "L2: one release after wrong length" one_release
    one_next "wrong length"

    # df reporting 1 MiB (1024 KiB) free in TMPDIR: refused with 0 network requests.
    fresh; SCRIPT="$BIG_INSTALLER"
    tool "$ROOM/bin" df 'echo "Filesystem 1024-blocks Used Available Capacity Mounted on"; echo "/dev/fake 10240 9216 1024 90% /tmp"'
    PATH_T="$ROOM/bin:$PATH_T"
    run
    is "df tmp full: exit" "$RC" 1
    check "L1: df tmp full makes no request" [ -z "$(my_requests)" ]
    check "df tmp full: nothing written" nothing_written
    check "df tmp full: names needed and free" out_has "1.0 MiB free"
    check "df tmp full: next names TMPDIR" grep -q '^    next: .*TMPDIR' "$OUT"
    one_next "df tmp full"

    # df reporting plenty for TMPDIR, 1 MiB free for install folder: next names --prefix.
    fresh; SCRIPT="$BIG_INSTALLER"
    tool "$ROOM/bin" df "case \"\$*\" in *\"$TMP_T\"*) echo \"Filesystem 1024-blocks Used Available Capacity Mounted on\"; echo \"/dev/fake 1000000 0 1000000 0% /tmp\" ;; *) echo \"Filesystem 1024-blocks Used Available Capacity Mounted on\"; echo \"/dev/fake 10240 9216 1024 90% /home\" ;; esac"
    PATH_T="$ROOM/bin:$PATH_T"
    run
    is "df install full: exit" "$RC" 1
    check "L1: df install full makes no request" [ -z "$(my_requests)" ]
    check "df install full: nothing written" nothing_written
    check "df install full: next names --prefix" grep -q '^    next: .*--prefix' "$OUT"
    one_next "df install full"
}

t_progress() {
    # Slow server on a terminal: row rewritten at least twice with meter, ends verified.
    fresh; SCRIPT="$BIG_INSTALLER"
    RELEASE="http://127.0.0.1:$PORT/$ID/slow"
    run_tty 100 --yes
    is "slow tty: exit" "$RC" 0
    check "slow tty: contains carriage return" grep -q "$CR" "$OUT"
    check "slow tty: contains meter glyphs" out_has "▪"
    check "slow tty: contains MiB progress" out_has " of "
    check "slow tty: rewritten at least twice" \
        [ "$(tr '\r' '\n' <"$OUT" | grep -c ' of .* MiB')" -ge 2 ]
    check "slow tty: never moves cursor up" bash -c '! grep -qE "\x1b\[[0-9]*A" "$1"' _ "$OUT"
    check "slow tty: ends with verified row" bash -c 'python3 -I "$1" show "$2" | grep -q "● writfold         verified"' _ "$TERMINAL" "$OUT"

    # Without a terminal: no CR, no ESC.
    fresh; SCRIPT="$BIG_INSTALLER"
    RELEASE="http://127.0.0.1:$PORT/$ID/slow"
    run --yes
    is "slow pipe: exit" "$RC" 0
    check "L11: slow pipe has no carriage return" no_return
    check "L11: slow pipe has no escape" no_escape

    # Another version (--version V) on a terminal: says downloading, no meter.
    fresh; RELEASE="http://127.0.0.1:$PORT/$ID/slow"
    run_tty 100 --version 9.9.8 --yes
    is "unpinned tty: exit" "$RC" 0
    check "unpinned tty: says downloading" out_has "downloading"
    check "unpinned tty: no meter" out_lacks "▪"

    # ASCII progress meter with WRITFOLD_ASCII=1 and NO_COLOR=1: no ESC, uses #/.
    fresh; SCRIPT="$BIG_INSTALLER"
    RELEASE="http://127.0.0.1:$PORT/$ID/slow"
    EXTRA_ENV=(WRITFOLD_ASCII=1 NO_COLOR=1)
    run_tty 100 --yes
    is "ascii progress: exit" "$RC" 0
    check "L11: NO_COLOR progress has no ESC" no_escape
    check "ascii progress: uses # or . meter" bash -c 'grep -qE "[#.]" "$1"' _ "$OUT"

    # After INT during a slow download on a terminal: no child process left.
    fresh; SCRIPT="$BIG_INSTALLER"
    tool "$ROOM/bin" curl "sleep 0.35; kill -INT 0; sleep 1"
    PATH_T="$ROOM/bin:$PATH_T"
    run_tty 100 --yes
    is "INT during progress: exit 130" "$RC" 130
    check "L1: INT during progress installs nothing" [ ! -e "$HOME_T/.local" ]
    check "INT during progress: temp folder removed" [ -z "$(ls -A "$TMP_T")" ]
    # Verify no stray sleep/watcher process referencing this room remains.
    sleep 0.1
    check "INT during progress: no child left behind" \
        bash -c '! ps -eo args= | grep -F "$1" | grep -v grep >/dev/null' _ "$ROOM"
}

t_terminal() {
    # Terminal run with fake `choose` returning nothing.
    fresh; run_tty 100
    is "exit" "$RC" 0
    check "both installed" [ -x "$PREFIX/writfold" -a -x "$PREFIX/writfold-agent" ]
    check "no Proceed question" out_lacks "Proceed"
    check "no [y/N] question" out_lacks "[y/N]"
    is "choose called once" "$(choose_calls)" 1
    is "L5: empty choose does not call claude" "$(claude_calls)" 0
    check "L5: empty choose says nothing optional was added" out_has "nothing optional was added"
    check "colour: 16" out_has "$ESC[22;32m"
    screen fresh-tty

    # Terminal run with fake `choose` ticking plugin.
    fresh; EXTRA_ENV=(FAKE_CHOOSE_OUT="plugin\n"); run_tty 100
    is "tick plugin: exit" "$RC" 0
    is "L7: tick plugin calls claude twice" "$(cat "$ROOM/claude.log" 2>/dev/null)" "plugin marketplace add writfold-dev/writfold
plugin install writfold@writfold"
    check "tick plugin: receipt says ticked by you" out_has "ticked by you"
    check "L5: tick plugin does not add crawler" [ ! -e "$PREFIX/writfold-crawl" ]
    screen yes-tty
}

t_choose() {
    # Arguments passed to choose contain both exact claude commands and claude folder.
    fresh; EXTRA_ENV=(SHELL=/bin/bash); run_tty 100
    is "choose args: exit" "$RC" 0
    check "choose got marketplace cmd" grep -qFx "claude plugin marketplace add writfold-dev/writfold" "$ROOM/choose.argv"
    check "choose got plugin cmd" grep -qFx "claude plugin install writfold@writfold" "$ROOM/choose.argv"
    check "choose got ~/.claude" grep -qF "~/.claude" "$ROOM/choose.argv"
    check "choose got plugin row" grep -qFx "plugin" "$ROOM/choose.argv"
    check "choose got crawl row" grep -qFx "crawl" "$ROOM/choose.argv"
    check "choose got path row" grep -qFx "path" "$ROOM/choose.argv"

    # CLAUDE_CONFIG_DIR set: plugin row IS offered and names that folder.
    fresh; EXTRA_ENV=(CLAUDE_CONFIG_DIR="$HOME_T/cc"); run_tty 100
    is "CLAUDE_CONFIG_DIR: exit" "$RC" 0
    check "CLAUDE_CONFIG_DIR: plugin offered" grep -qFx "plugin" "$ROOM/choose.argv"
    check "CLAUDE_CONFIG_DIR: names folder" grep -qF "~/cc" "$ROOM/choose.argv"

    # Tick crawl only.
    fresh; EXTRA_ENV=(FAKE_CHOOSE_OUT="crawl\n"); run_tty 100
    is "tick crawl: exit" "$RC" 0
    check "tick crawl: crawler installed" [ -x "$PREFIX/writfold-crawl" ]
    is "tick crawl: crawler bytes" "$(sum_of "$PREFIX/writfold-crawl")" "$CRAWL_SHA"
    check "L2: one release after optional crawl" one_release
    is "L7: tick crawl did not call claude" "$(claude_calls)" 0

    # Tick both plugin and crawl.
    fresh; EXTRA_ENV=(FAKE_CHOOSE_OUT="plugin\ncrawl\n"); run_tty 100
    is "tick both: exit" "$RC" 0
    is "tick both: claude called twice" "$(claude_calls)" 2
    check "tick both: crawler installed" [ -x "$PREFIX/writfold-crawl" ]

    # Unoffered id ignored with warning, nothing done.
    fresh; EXTRA_ENV=(FAKE_CHOOSE_OUT="bogus\n"); run_tty 100
    is "unoffered id: exit" "$RC" 0
    check "L5: unoffered id warns" out_has "ignored unknown choice"
    is "L5: unoffered id does not call claude" "$(claude_calls)" 0
    check "L5: unoffered id does not install crawler" [ ! -e "$PREFIX/writfold-crawl" ]

    # Unoffered 'plugin' when --no-plugin was passed.
    fresh; EXTRA_ENV=(FAKE_CHOOSE_OUT="plugin\n"); run_tty 100 --no-plugin
    is "unoffered plugin: exit" "$RC" 0
    check "L5: unoffered plugin warns" out_has "ignored unknown choice"
    is "L7: unoffered plugin does not call claude" "$(claude_calls)" 0

    # choose exits 130 (Ctrl+C): exit 130, Writfold stays installed, nothing optional added.
    fresh; EXTRA_ENV=(FAKE_CHOOSE_RC=130); run_tty 100
    is "L5: choose 130 exit" "$RC" 130
    check "choose 130: both files stay" [ -x "$PREFIX/writfold" -a -x "$PREFIX/writfold-agent" ]
    check "choose 130: message" out_has "stopped by you · Writfold is installed · nothing optional was added"
    is "L7: choose 130 did not call claude" "$(claude_calls)" 0

    # choose exits 2 (cannot draw): exit 0, names flags, nothing optional added.
    fresh; EXTRA_ENV=(FAKE_CHOOSE_RC=2); run_tty 100
    is "L5: choose exit 2 returns 0" "$RC" 0
    check "choose exit 2: says not asked" out_has "not asked, the list could not be drawn"
    check "choose exit 2: names --plugin" out_has "--plugin"
    check "choose exit 2: names --crawl" out_has "--crawl"
    is "choose exit 2: claude not called" "$(claude_calls)" 0

    # Older release (7.7.7) whose agent lacks `choose`: exit 0, names flags.
    fresh; run_tty 100 --version 7.7.7
    is "old agent without choose: exit 0" "$RC" 0
    check "old agent without choose: says not asked" out_has "not asked, the list could not be drawn"
    check "old agent without choose: both installed" [ -x "$PREFIX/writfold" -a -x "$PREFIX/writfold-agent" ]

    # Crawler checksum mismatch after ticking crawl: crawler not installed, two files stay, exit 1, refusal says both.
    fresh; SCRIPT="$WORK/badpin-writfold-crawl.sh"; EXTRA_ENV=(FAKE_CHOOSE_OUT="crawl\n")
    run_tty 100
    is "optional crawl bad pin: exit 1" "$RC" 1
    check "L1: optional crawl bad pin did not install crawler" [ ! -e "$PREFIX/writfold-crawl" ]
    check "optional crawl bad pin: two files stay" [ -x "$PREFIX/writfold" -a -x "$PREFIX/writfold-agent" ]
    check "optional crawl bad pin: refusal says both" out_has "writfold-crawl was not installed; Writfold stays installed"
}

t_path_row() {
    # Existing .bashrc with trailing newline: unticked leaves all dot files unchanged.
    fresh; printf '# my bashrc\n' >"$HOME_T/.bashrc"; printf '# prof\n' >"$HOME_T/.profile"
    local before_dots; before_dots="$(dotfiles_of)"
    EXTRA_ENV=(SHELL=/bin/bash); run_tty 100
    is "path unticked: exit" "$RC" 0
    is "L6: unticked leaves dot files unchanged" "$(dotfiles_of)" "$before_dots"
    check "path unticked: warning printed" out_has "is not on your PATH, and no startup file was edited"

    # Ticked: old bytes are exact prefix, rest is exact one line, next says open a new terminal.
    fresh; printf '# my bashrc\n' >"$HOME_T/.bashrc"; printf '# prof\n' >"$HOME_T/.profile"
    local prof_sha; prof_sha="$(sum_of "$HOME_T/.profile")"
    EXTRA_ENV=(SHELL=/bin/bash FAKE_CHOOSE_OUT="path\n"); run_tty 100
    is "path ticked: exit" "$RC" 0
    is "L6: .bashrc exact content" "$(cat "$HOME_T/.bashrc")" '# my bashrc
export PATH="$HOME/.local/bin:$PATH"  # added by the Writfold installer'
    is "L6: .profile unchanged" "$(sum_of "$HOME_T/.profile")" "$prof_sha"
    check "path ticked: receipt" out_has "added · the last line of ~/.bashrc · ticked by you"
    check "path ticked: no warning" out_lacks "not on your PATH"
    check "path ticked: next opens new terminal" out_has "next: open a new terminal, go to a project and type writfold, then /login"

    # Existing .bashrc WITHOUT trailing newline gets one first.
    fresh; printf '# no newline' >"$HOME_T/.bashrc"
    EXTRA_ENV=(SHELL=/bin/bash FAKE_CHOOSE_OUT="path\n"); run_tty 100
    is "path no-nl: exit" "$RC" 0
    is "L6: .bashrc gets newline then line" "$(cat "$HOME_T/.bashrc")" '# no newline
export PATH="$HOME/.local/bin:$PATH"  # added by the Writfold installer'

    # Second fresh run does NOT offer path when .bashrc already names the folder.
    rm -rf "$PREFIX" "$ROOM/choose.argv" "$ROOM/choose.log"
    EXTRA_ENV=(SHELL=/bin/bash); run_tty 100
    is "second run: exit" "$RC" 0
    check "second run: path not offered" bash -c '! grep -qFx "path" "$1"' _ "$ROOM/choose.argv"

    # zsh honours ZDOTDIR.
    fresh; mkdir -p "$HOME_T/zcfg"; printf '# z\n' >"$HOME_T/zcfg/.zshrc"
    EXTRA_ENV=(SHELL=/bin/zsh ZDOTDIR="$HOME_T/zcfg" FAKE_CHOOSE_OUT="path\n"); run_tty 100
    is "zsh ZDOTDIR: exit" "$RC" 0
    is "L6: ZDOTDIR/.zshrc appended" "$(tail -n 1 "$HOME_T/zcfg/.zshrc")" \
        'export PATH="$HOME/.local/bin:$PATH"  # added by the Writfold installer'

    # Not offered when on PATH, when shell is fish, or without terminal.
    fresh; PATH_T="$PREFIX:$PATH_T"; EXTRA_ENV=(SHELL=/bin/bash); run_tty 100
    check "on PATH: path not offered" bash -c '! grep -qFx "path" "$1"' _ "$ROOM/choose.argv"
    fresh; EXTRA_ENV=(SHELL=/usr/bin/fish); run_tty 100
    check "fish: path not offered" bash -c '! grep -qFx "path" "$1"' _ "$ROOM/choose.argv"
    check "fish: next uses fish_add_path" out_has 'fish_add_path "$HOME/.local/bin"'
    fresh; printf '# x\n' >"$HOME_T/.bashrc"; before_dots="$(dotfiles_of)"
    EXTRA_ENV=(SHELL=/bin/bash); run
    is "L6: no tty leaves .bashrc unchanged" "$(dotfiles_of)" "$before_dots"

    # Read-only .bashrc with path ticked: red row, line shown, Writfold stays installed, exit 1.
    if [ "$(id -u)" != 0 ]; then
        fresh; printf '# ro\n' >"$HOME_T/.bashrc"; chmod 444 "$HOME_T/.bashrc"
        EXTRA_ENV=(SHELL=/bin/bash FAKE_CHOOSE_OUT="path\n"); run_tty 100
        is "ro .bashrc: exit 1" "$RC" 1
        check "ro .bashrc: red row says not added" out_has "not added: could not write to ~/.bashrc"
        check "ro .bashrc: shows line to add" out_has 'export PATH="$HOME/.local/bin:$PATH"  # added by the Writfold installer'
        check "ro .bashrc: Writfold stays installed" [ -x "$PREFIX/writfold" -a -x "$PREFIX/writfold-agent" ]
        chmod 644 "$HOME_T/.bashrc"
    fi
}

t_same_rows() {
    # L10: terminal output with escapes/CR stripped equals piped output (when no question).
    local flagset
    for flagset in "--yes" "--core" "--dry-run"; do
        fresh; PATH_T="$WORK/net-curl:$WORK/bin-all"; run $flagset
        python3 -I "$TERMINAL" show "$OUT" | sed "s|$ROOM|R|g" >"$WORK/plain.$SH_ID"
        fresh; PATH_T="$WORK/net-curl:$WORK/bin-all"; run_tty 80 $flagset
        is "L10 ($flagset): tty exit" "$RC" 0
        check "L10: terminal rows equal piped rows ($flagset)" \
            cmp -s "$WORK/plain.$SH_ID" <(python3 -I "$TERMINAL" show "$OUT" | sed "s|$ROOM|R|g")
    done
}

t_colour() {
    fresh; EXTRA_ENV=(NO_COLOR=1); run_tty 100 --yes
    check "L11: NO_COLOR has no escape" no_escape
    screen fresh-no-color
    fresh; EXTRA_ENV=(TERM=dumb); run_tty 100
    is "dumb: exit" "$RC" 0
    check "L11: dumb has no escape" no_escape
    check "L11: dumb has no carriage return" no_bare_return
    check "L11: dumb has no meter" out_lacks "▪"
    is "L4: dumb never calls choose" "$(choose_calls)" 0
    check "dumb: says why" out_has "not asked, TERM is dumb"
    fresh; EXTRA_ENV=(COLORTERM=truecolor); run_tty 100 --yes
    check "24-bit green" out_has "$ESC[22;38;2;93;187;116m"
    fresh; EXTRA_ENV=(LANG=C NO_COLOR=1); run --no-plugin
    is "C locale: exit" "$RC" 0
    check "C locale: ASCII only" [ -z "$(LC_ALL=C tr -d '\n -~' <"$OUT")" ]
    screen fresh-ascii
    fresh; EXTRA_ENV=(WRITFOLD_ASCII=1); run --dry-run
    check "WRITFOLD_ASCII: ASCII only" [ -z "$(LC_ALL=C tr -d '\n -~' <"$OUT")" ]
}

t_narrow() {
    fresh; run_tty 60
    is "exit" "$RC" 0
    check "L15: fresh at 60 cols has no row over 60 cells" [ "$(python3 -I "$TERMINAL" widest "$OUT")" -le 60 ]
    screen fresh-60
    fresh; run_tty 60 --dry-run
    check "L15: dry run at 60 cols has no row over 60 cells" [ "$(python3 -I "$TERMINAL" widest "$OUT")" -le 60 ]
    fresh; SCRIPT="$WORK/badpin-writfold-agent.sh"; run_tty 60
    check "L15: refusal at 60 cols has no row over 60 cells" [ "$(python3 -I "$TERMINAL" widest "$OUT")" -le 60 ]
    screen checksum-60
    fresh; old_install 9.9.9 writfold writfold-agent writfold-crawl; run_tty 60 --uninstall
    check "L15: uninstall at 60 cols has no row over 60 cells" [ "$(python3 -I "$TERMINAL" widest "$OUT")" -le 60 ]
}

t_no_question() {
    fresh; run_tty 100 --yes
    is "--yes: exit" "$RC" 0
    is "L4: --yes never calls choose" "$(choose_calls)" 0
    is "L7: --yes never calls claude" "$(claude_calls)" 0
    fresh; run_tty 100 --core
    is "--core: exit" "$RC" 0
    is "L4: --core never calls choose" "$(choose_calls)" 0
    fresh; run_tty 100 --no-plugin --crawl
    is "nothing to offer: exit" "$RC" 0
    is "L4: nothing to offer never calls choose" "$(choose_calls)" 0
    # Output sent to a file, with a terminal present.
    fresh; environment
    python3 -I "$TERMINAL" run 100 "$ROOM/tty" -- "${ENVIRONMENT[@]}" sh -c 'exec "$@" >"$0"' "$OUT" "$SH_PATH" "$SCRIPT"
    is "L4: output to file exit" "$?" 0
    check "L4: output to file writes nothing to tty" [ -z "$(cat "$ROOM/tty")" ]
    is "L4: output to file never calls choose" "$(choose_calls)" 0
    check "L11: output to file has no escape" no_escape
}

t_plugin_flag() {
    fresh; run --plugin
    is "exit" "$RC" 0
    is "L7: --plugin calls claude twice" "$(claude_calls)" 2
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
    check "L2: one release after update" one_release
    check "no leftovers" no_leftovers
    screen update
    fresh; old_install 9.9.8 writfold; run
    check "L8: update adds agent" [ -x "$PREFIX/writfold-agent" ]
    check "L8: update does not add crawler" [ ! -e "$PREFIX/writfold-crawl" ]
    screen update-adds-agent
    fresh; old_install 9.9.8 writfold; run --core
    check "--core adds no agent" [ ! -e "$PREFIX/writfold-agent" ]
    fresh; old_install 9.9.8 writfold writfold-agent; run --core
    is "--core updates the agent that is there" "$(version_at writfold-agent)" "writfold-agent 9.9.9"
    fresh; old_install 9.9.8 writfold writfold-agent; EXTRA_ENV=(SHELL=/bin/bash); run_tty 100
    is "L8: update on terminal exit" "$RC" 0
    is "L8: update on terminal never calls choose" "$(choose_calls)" 0
    is "L7: update on terminal never calls claude" "$(claude_calls)" 0
    screen update-tty
}

t_current() {
    fresh; old_install 9.9.9 writfold writfold-agent; PATH_T="$PREFIX:$PATH_T"
    local inode; inode="$(stat -c %i "$PREFIX/writfold")"
    run
    is "exit" "$RC" 0
    check "L9: up to date makes no request" [ -z "$(my_requests)" ]
    is "not rewritten" "$(stat -c %i "$PREFIX/writfold")" "$inode"
    screen current
    run --dry-run
    check "L9: dry run up to date makes no request" [ -z "$(my_requests)" ]
    screen current-dry-run
    run --plugin
    is "--plugin still adds it" "$(claude_calls)" 2
    check "L9: --plugin up to date makes no request" [ -z "$(my_requests)" ]
    # A file that differs, or is missing, is fetched; the same one is left.
    rm "$PREFIX/writfold-agent"; run
    is "one missing: writfold left as it is" "$(stat -c %i "$PREFIX/writfold")" "$inode"
    check "one missing: put back" [ -x "$PREFIX/writfold-agent" ]
}

t_crawl() {
    fresh; run --crawl
    is "exit" "$RC" 0
    check "three files" [ -x "$PREFIX/writfold" -a -x "$PREFIX/writfold-agent" -a -x "$PREFIX/writfold-crawl" ]
    screen crawl
    fresh; EXTRA_ENV=(WRITFOLD_CRAWL=1); run --core
    check "WRITFOLD_CRAWL=1 with --core" [ -x "$PREFIX/writfold-crawl" -a ! -e "$PREFIX/writfold-agent" ]
}

unchanged() { [ "$(state_of)" = "$before" ]; }

t_checksum() {
    local v name
    for pair in 6.6.1:writfold 6.6.2:writfold-agent 6.6.3:writfold-crawl; do
        v="${pair%:*}"; name="${pair#*:}"
        fresh; old_install 9.9.8 writfold writfold-agent writfold-crawl; before="$(state_of)"
        run --version "$v"
        is "$name .sha256: exit" "$RC" 1
        check "$name .sha256: says which" out_has "not installed: $name is not the file"
        check "L1: $name .sha256 mismatch leaves folder unchanged" unchanged
        check "L2: one release after $name .sha256 mismatch" one_release
        one_next "$name .sha256"
        fresh; SCRIPT="$WORK/badpin-$name.sh"; run --crawl
        is "$name pin: exit" "$RC" 1
        check "L1: $name pin mismatch installs nothing" [ ! -e "$HOME_T/.local" ]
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
    check "L1: staged binary that fails leaves folder unchanged" unchanged
    check "L2: one release after not-run failure" one_release
    one_next "not run"
    screen refuse-does-not-run
}

t_download() {
    fresh; run --version 1.2.3
    is "no release: exit" "$RC" 1
    check "L1: no release installs nothing" [ ! -e "$HOME_T/.local" ]
    one_next "no release"
    screen refuse-no-release
    fresh; run --version 8.8.8
    is "no agent asset: exit" "$RC" 1
    check "no agent asset: names --core" out_has "-s -- --core --version 8.8.8"
    check "L1: no agent asset installs nothing" [ ! -e "$HOME_T/.local" ]
    screen refuse-no-agent
    fresh; old_install 9.9.8 writfold; before="$(state_of)"
    tool "$ROOM/bin" curl 'echo "curl: (6) Could not resolve host: github.com" >&2; exit 6'; PATH_T="$ROOM/bin:$PATH_T"; run
    is "network: exit" "$RC" 1
    check "L1: network failure leaves folder unchanged" unchanged
    one_next "network"
    screen refuse-network
    fresh; PATH_T="$WORK/net-wget:$WORK/bin-wget"; run --version 1.2.3
    check "wget 404" out_has "there is no release v1.2.3"
}

t_disk_full() {
    fresh; tool "$ROOM/bin" curl 'echo "curl: (23) Failure writing output to destination" >&2; exit 23'; PATH_T="$ROOM/bin:$PATH_T"; run
    is "while downloading: exit" "$RC" 1
    check "while downloading: says so" out_has "a download could not be written"
    check "L1: download disk full installs nothing" [ ! -e "$HOME_T/.local" ]
    one_next "download"
    # The staged file is /dev/full: every write to it fails as a full disk does.
    fresh; tool "$ROOM/bin" mktemp "case \"\$1\" in */.writfold-install.*) f=\"\${1%XXXXXX}full\"; $(command -v ln) -s /dev/full \"\$f\" && echo \"\$f\" ;; *) exec $(command -v mktemp) \"\$@\" ;; esac"
    PATH_T="$ROOM/bin:$PATH_T"; run
    is "while staging: exit" "$RC" 1
    check "while staging: says so" out_has "is the disk full?"
    check "L1: staging disk full removes folder" [ ! -e "$HOME_T/.local" ]
    check "while staging: temporary folder removed" [ -z "$(ls -A "$TMP_T")" ]
    one_next "staging"
    screen refuse-disk-full
}

t_folder() {
    if [ "$(id -u)" != 0 ]; then
        fresh; mkdir -p "$HOME_T/ro"; chmod 555 "$HOME_T/ro"; run --prefix "$HOME_T/ro"
        is "read-only: exit" "$RC" 1
        check "read-only: mentions no sudo" out_has "never uses sudo"
        check "L1: read-only dir makes no request" [ -z "$(my_requests)" ]
        one_next "read-only"
        screen refuse-read-only
        fresh; mkdir -p "$ROOM/rotmp"; chmod 555 "$ROOM/rotmp"; TMP_T="$ROOM/rotmp"; run
        is "L1: unwritable tmp dir exit" "$RC" 1
        check "L1: unwritable tmp dir installs nothing" [ ! -e "$HOME_T/.local" ]
        chmod 755 "$ROOM/rotmp"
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
    # 1. Root in root's own home: installs, says `for root alone`.
    fresh
    tool "$ROOM/bin" id 'echo 0'
    tool "$ROOM/bin" stat 'case "$*" in *"%u"*) echo 0 ;; *"%U"*) echo root ;; *) exec /usr/bin/stat "$@" ;; esac'
    PATH_T="$ROOM/bin:$PATH_T"; run
    is "root own home: exit" "$RC" 0
    check "root own home: says for root alone" out_has "for root alone"
    check "root own home: not without sudo" out_lacks "without sudo"

    # 2. Root in another user's home (sudo): refused before anything touched.
    fresh
    tool "$ROOM/bin" id 'echo 0'
    tool "$ROOM/bin" stat 'case "$*" in *"%u"*) echo 1000 ;; *"%U"*) echo alice ;; *) exec /usr/bin/stat "$@" ;; esac'
    PATH_T="$ROOM/bin:$PATH_T"; run
    is "sudo other home: exit 1" "$RC" 1
    check "L1: sudo other home makes no request" [ -z "$(my_requests)" ]
    check "sudo other home: nothing written" nothing_written
    check "sudo other home: names owner" out_has "belongs to alice"
    check "sudo other home: says files belong to root" out_flat_has "would belong to root"
    check "sudo other home: next without sudo" out_has "next: run the same command without sudo"
    one_next "sudo other home"

    # 3. Root with --prefix in root-owned folder: installs, says `as root`.
    fresh; mkdir -p "$ROOM/rootbin"
    tool "$ROOM/bin" id 'echo 0'
    tool "$ROOM/bin" stat 'case "$*" in *"%u"*) echo 0 ;; *"%U"*) echo root ;; *) exec /usr/bin/stat "$@" ;; esac'
    PATH_T="$ROOM/bin:$PATH_T"; run --prefix "$ROOM/rootbin"
    is "root --prefix: exit" "$RC" 0
    check "root --prefix: installed" [ -x "$ROOM/rootbin/writfold" ]
    check "root --prefix: says as root" out_has ", as root"
}

t_uninstall() {
    # Full install with crawl + user config/state + claude dir + PATH line.
    fresh; EXTRA_ENV=(SHELL=/bin/bash); run --crawl
    mkdir -p "$HOME_T/.config/writfold" "$HOME_T/.local/state/writfold" "$HOME_T/.claude"
    printf 'token=secret\n' >"$HOME_T/.config/writfold/auth"
    printf 'state=1\n' >"$HOME_T/.local/state/writfold/journal"
    printf '{"ok":true}\n' >"$HOME_T/.claude/settings.json"
    printf '# rc\nexport PATH="$HOME/.local/bin:$PATH"  # added by the Writfold installer\n' >"$HOME_T/.bashrc"
    local c_sha s_sha cl_sha rc_sha
    c_sha="$(sum_of "$HOME_T/.config/writfold/auth")"
    s_sha="$(sum_of "$HOME_T/.local/state/writfold/journal")"
    cl_sha="$(sum_of "$HOME_T/.claude/settings.json")"
    rc_sha="$(sum_of "$HOME_T/.bashrc")"
    # Clear server ID tracking by bumping ID for uninstall.
    ID="${ID}u"; RELEASE="http://127.0.0.1:$PORT/$ID"

    # --uninstall --dry-run removes nothing and prints the paths.
    run --uninstall --dry-run
    is "uninstall dry-run: exit 0" "$RC" 0
    check "uninstall dry-run: files still exist" [ -x "$PREFIX/writfold" -a -x "$PREFIX/writfold-agent" -a -x "$PREFIX/writfold-crawl" ]
    check "uninstall dry-run: prints writfold path" out_has "~/.local/bin/writfold"
    check "uninstall dry-run: prints agent path" out_has "~/.local/bin/writfold-agent"
    check "uninstall dry-run: prints crawl path" out_has "~/.local/bin/writfold-crawl"
    check "uninstall dry-run: no requests" [ -z "$(my_requests)" ]

    # Real --uninstall removes all three binaries and keeps all user files untouched.
    run --uninstall
    is "uninstall: exit 0" "$RC" 0
    check "uninstall: writfold removed" [ ! -e "$PREFIX/writfold" ]
    check "uninstall: agent removed" [ ! -e "$PREFIX/writfold-agent" ]
    check "uninstall: crawl removed" [ ! -e "$PREFIX/writfold-crawl" ]
    check "uninstall: no server requests" [ -z "$(my_requests)" ]
    is "uninstall: config untouched" "$(sum_of "$HOME_T/.config/writfold/auth")" "$c_sha"
    is "uninstall: state untouched" "$(sum_of "$HOME_T/.local/state/writfold/journal")" "$s_sha"
    is "L7: uninstall claude dir untouched" "$(sum_of "$HOME_T/.claude/settings.json")" "$cl_sha"
    is "L6: uninstall .bashrc untouched" "$(sum_of "$HOME_T/.bashrc")" "$rc_sha"
    is "L7: uninstall never calls claude" "$(claude_calls)" 0
    check "uninstall: names config & state rm cmd" out_has "rm -r ~/.config/writfold ~/.local/state/writfold"
    check "uninstall: names plugin uninstall cmd" out_has "claude plugin uninstall writfold@writfold"
    check "uninstall: names PATH line in .bashrc" out_has "the line of ~/.bashrc marked"

    # Custom XDG_CONFIG_HOME / XDG_STATE_HOME are honoured.
    fresh; old_install 9.9.9 writfold
    EXTRA_ENV=(XDG_CONFIG_HOME="$HOME_T/mycfg" XDG_STATE_HOME="$HOME_T/mystate")
    run --uninstall
    check "uninstall: honours XDG_CONFIG_HOME and XDG_STATE_HOME" out_has "rm -r ~/mycfg/writfold ~/mystate/writfold"

    # Non-Writfold file named writfold is left intact and named.
    fresh; mkdir -p "$PREFIX"
    printf '#!/bin/sh\necho "other-tool 1.0"\n' >"$PREFIX/writfold"
    chmod 755 "$PREFIX/writfold"
    local other_sha; other_sha="$(sum_of "$PREFIX/writfold")"
    old_install 9.9.9 writfold-agent
    run --uninstall
    is "non-writfold: exit 0" "$RC" 0
    is "non-writfold: writfold kept byte for byte" "$(sum_of "$PREFIX/writfold")" "$other_sha"
    check "non-writfold: agent removed" [ ! -e "$PREFIX/writfold-agent" ]
    check "non-writfold: row says left" out_has "left · not Writfold"

    # Nothing installed: exit 0 and one row.
    fresh; run --uninstall
    is "nothing installed: exit 0" "$RC" 0
    check "nothing installed: says nothing to remove" out_has "nothing to remove"
}

t_dry_run() {
    fresh; run --dry-run --crawl --plugin
    is "exit" "$RC" 0
    check "L3: dry run writes nothing" nothing_written
    check "L3: dry run makes no request" [ -z "$(my_requests)" ]
    is "L7: dry run never calls claude" "$(claude_calls)" 0
    screen dry-run

    fresh; EXTRA_ENV=(SHELL=/bin/bash); run_tty 100 --dry-run
    check "on a terminal: names the optional list" out_has "on a terminal, after the install, each only if you tick it:"
    check "on a terminal: names crawler offer" out_has "~/.local/bin/writfold-crawl"
    check "on a terminal: names PATH offer" out_has "~/.bashrc"
}

# L3 set-comparison table across all flag sets: every path created, changed or
# removed in HOME/TMP and every requested URL must be named by `--dry-run`.
t_law_l3_table() {
    local case_name args_str p rel short_p req asset_name missing
    for case_name in default core crawl plugin agent version prefix uninstall; do
        fresh
        case "$case_name" in
            default)   set -- ;;
            core)      set -- --core ;;
            crawl)     set -- --crawl ;;
            plugin)    set -- --plugin ;;
            agent)     set -- --agent ;;
            version)   set -- --version 9.9.8 ;;
            prefix)    set -- --prefix "$HOME_T/custom-bin" ;;
            uninstall) old_install 9.9.9 writfold writfold-agent writfold-crawl; set -- --uninstall ;;
        esac
        local before_dry; before_dry="$(state_of)"
        run --dry-run "$@"
        is "L3 ($case_name): dry-run exit" "$RC" 0
        check "L3 ($case_name): dry-run writes nothing" [ "$(state_of)" = "$before_dry" ]
        check "L3 ($case_name): dry-run makes no request" [ -z "$(my_requests)" ]
        cp "$OUT" "$ROOM/plan"

        # Snapshot files (path + sha256) before real run.
        (cd "$ROOM" && find home tmp -type f -exec sha256sum {} + 2>/dev/null | sort) >"$ROOM/before.files"
        run "$@"
        is "L3 ($case_name): real run exit" "$RC" 0
        (cd "$ROOM" && find home tmp -type f -exec sha256sum {} + 2>/dev/null | sort) >"$ROOM/after.files"

        # Every file created, modified, or removed in home/tmp must appear in plan.
        missing=""
        while IFS= read -r rel; do
            [ -n "$rel" ] || continue
            case "$rel" in
                home/*) short_p="~/${rel#home/}" ;;
                tmp/*)  short_p="$ROOM/$rel" ;;
                *)      short_p="$rel" ;;
            esac
            if ! grep -qF -- "$short_p" "$ROOM/plan"; then
                missing="$missing $short_p"
            fi
        done < <(comm -3 "$ROOM/before.files" "$ROOM/after.files" | sed 's/^[[:space:]]*//' | awk '{ print $2 }' | sort -u)
        check "L3 ($case_name): dry-run named every touched path (missing:$missing)" [ -z "$missing" ]

        # Every requested URL asset must be named by dry-run.
        missing=""
        for req in $(my_requests); do
            asset_name="$(basename "${req%.sha256}")"
            if ! grep -qF -- "$asset_name and its .sha256" "$ROOM/plan"; then
                missing="$missing $req"
            fi
        done
        check "L3 ($case_name): dry-run named every requested URL (missing:$missing)" [ -z "$missing" ]
    done
}

# The fake tool presses Ctrl+C (the whole process group gets it) at its step.
t_interrupt() {
    local stage_name
    fresh; tool "$ROOM/bin" curl 'kill -INT 0; sleep 1'; PATH_T="$ROOM/bin:$PATH_T"; run
    is "download: exit" "$RC" 130
    check "L1: INT during download installs nothing" [ ! -e "$HOME_T/.local" ]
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
        check "L2: one release after INT in $stage_name" one_release
        check "$stage_name: no leftovers" no_leftovers
    done
    # During the renames: held until both are done.
    fresh; old_install 9.9.8 writfold writfold-agent
    tool "$ROOM/bin" mv "kill -INT 0; exec $(command -v mv) \"\$@\""; PATH_T="$ROOM/bin:$PATH_T"; run
    is "rename: exit" "$RC" 130
    is "rename: new writfold" "$(version_at writfold)" "writfold 9.9.9"
    is "rename: new agent" "$(version_at writfold-agent)" "writfold-agent 9.9.9"
    check "L2: one release after INT during renames" one_release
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
    check "L1: wget mismatch refused, nothing installed" [ "$RC" = 1 -a ! -e "$HOME_T/.local" ]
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
    check "help: --uninstall listed" out_has "--uninstall"
    check "help: --agent under Still taken" grep -q '^  --agent ' <(sed -n '/^Still taken:/,/^$/p' "$OUT")
    check "help: nothing written" nothing_written
}

# L12: A download cut short runs nothing: every twentieth line, and each of
# the last five, and every byte prefix of the last line.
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
    check "L12: $ran cuts write nothing" nothing_written
    check "L12: cut makes no request" [ -z "$(my_requests)" ]
    is "L12: cut never calls claude" "$(claude_calls)" 0
    check "L12: cut prints no screen" out_lacks "Writfold 9"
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
    OUT=/nonexistent
    check "dash -n" dash -n "$SRC"
    check "bash -n" bash -n "$SRC"
    check "bash --posix -n" bash --posix -n "$SRC"
    check "L14: no sudo invocation in the script" bash -c '! grep -nE "(^|[;&|[:space:]])sudo[[:space:]]+[a-z-]" "$1" | grep -v "^[0-9]*:#" | grep -v "without sudo\|uses sudo\|no sudo"' _ "$SRC"
    check "L13: stty is only asked the size" bash -c '! grep -v "^ *#" "$1" | grep -E "stty" | grep -v "stty size </dev/tty"' _ "$SRC"
    check "L13: no read from /dev/tty" bash -c '! grep -v "^ *#" "$1" | grep -E "read[[:space:]].*</dev/tty"' _ "$SRC"
    check "L12: last line is the guarded call" [ "$(tail -n 1 "$SRC")" = '{ main "$@"; }' ]
    check "the header's steps are in main" steps_are_in_main
    check "stamping changes exactly the seven pin lines" [ "$(diff "$SRC" "$INSTALLER" | grep -c '^>')" = 7 ]
    local key
    for key in SHA256 AGENT_SHA256 CRAWL_SHA256; do
        check "the $key pin in the source" grep -q "^WRITFOLD_DEFAULT_$key=\"[0-9a-f]\{64\}\"\$" "$SRC"
    done
    for key in SIZE AGENT_SIZE CRAWL_SIZE; do
        check "the $key pin in the source" grep -q "^WRITFOLD_DEFAULT_$key=\"[0-9]\+\"\$" "$SRC"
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
    SH_ID="$1" SH_NAME="$2" SH_PATH="$3" NAME="$4" SEND=""
    LOG="$WORK/logs/$SH_ID.$NAME"
    : >"$LOG"
    "$NAME"
}

if [ -z "${ONLY:-}" ] || [ "${ONLY:-}" = t_static ]; then
    (one static static /bin/sh t_static)
fi
ids=()
if [ "${ONLY:-}" != t_static ]; then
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
fi

total_fail=0 total_pass=0
for id in static "${ids[@]}"; do
    ls "$WORK/logs/$id".* >/dev/null 2>&1 || continue
    pass="$(cat "$WORK/logs/$id".* | grep -c '^P')"
    fail="$(cat "$WORK/logs/$id".* | grep -c '^F ')"
    cat "$WORK/logs/$id".* | grep -v '^P'
    printf '%-13s %d passed, %d failed\n' "$id" "$pass" "$fail"
    total_pass=$((total_pass + pass)) total_fail=$((total_fail + fail))
done

# Per-law summary (L1..L15).
if [ -z "${ONLY:-}" ]; then
    printf '\nLaws:\n'
    missing_laws=0
    for n in $(seq 1 15); do
        lp="$(cat "$WORK/logs"/* | grep -c "^P L$n\$")"
        lf="$(cat "$WORK/logs"/* | grep -c "^F L$n ")"
        printf '  %-4s %3d passed, %d failed\n' "L$n" "$lp" "$lf"
        if [ "$lp" -eq 0 ] && [ "$lf" -eq 0 ]; then
            echo "  ERROR: no checks ran for L$n"
            missing_laws=$((missing_laws + 1))
        fi
    done
    [ "$missing_laws" -eq 0 ] || total_fail=$((total_fail + missing_laws))
fi

printf 'total         %d passed, %d failed\n' "$total_pass" "$total_fail"
[ "$total_fail" = 0 ]
