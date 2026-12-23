#!/usr/bin/env bash
# Run an install.sh against the real published releases, in throwaway homes:
# fresh, already current, an update from the release before (with and without
# the agent), --core, the old --agent and --dry-run. No claude on PATH, no terminal, and
# nothing outside a temporary folder is written.
#
#   bash scripts/rehearse_install.sh [INSTALL_SH] [PREVIOUS_VERSION]
#
# INSTALL_SH defaults to this checkout's; the release under test is the one it
# pins, so it runs after the `site` step has stamped a release. The first
# install downloads from GitHub; everything after it comes from a loopback
# copy in $WRITFOLD_REHEARSAL_CACHE (default: under TMPDIR), kept between runs.
# Unlike scripts/test_install.sh it needs the network.
set -u
here=$(cd "$(dirname "$0")" && pwd)
script=${1:-$here/../install.sh}
pin() { sed -n "s/^$1=\"\\([^\"]*\\)\"\$/\\1/p" "$script" | head -n 1; }
new=$(pin WRITFOLD_DEFAULT_VERSION)
[ -n "$new" ] || { echo "no pinned version in $script" >&2; exit 2; }
prev=${2:-${new%.*}.$((${new##*.} - 1))}
upstream=https://github.com/writfold-dev/writfold/releases/download
suffix=x86_64-linux-musl
cache=${WRITFOLD_REHEARSAL_CACHE:-${TMPDIR:-/tmp}/writfold-rehearsal-$(id -u)}
run=$(mktemp -d "${TMPDIR:-/tmp}/writfold-rehearse.XXXXXX") || exit 2
cp "$script" "$run/install.sh" || exit 2
server=
trap '[ -z "$server" ] || kill "$server" 2>/dev/null' EXIT
passed=0 failed=0
ok() { passed=$((passed + 1)); echo "  ok    $1"; }
bad() { failed=$((failed + 1)); echo "  FAIL  $1"; }
check() { local what=$1; shift; if "$@" >/dev/null 2>&1; then ok "$what"; else bad "$what"; fi; }
says() { check "it says: $1" grep -qF -- "$1" "$run/out"; }
home() { H=$run/$1; mkdir -p "$H"; }
# in_home COMMAND...: with HOME and every XDG folder in $H, and no terminal.
in_home() {
    env -i HOME="$H" XDG_CONFIG_HOME="$H/.config" XDG_DATA_HOME="$H/.local/share" \
        XDG_STATE_HOME="$H/.local/state" XDG_CACHE_HOME="$H/.cache" CLAUDE_CONFIG_DIR="$H/.claude" \
        PATH=/usr/bin:/bin ${base:+WRITFOLD_DOWNLOAD_BASE="$base"} setsid -w "$@"
}
# install SCRIPT ARGS...: piped into sh, as `curl | sh` does it.
install() {
    local s=$1; shift
    in_home sh -s -- "$@" < "$s" > "$run/out" 2>&1
    status=$?
    sed 's/^/      | /' "$run/out"
    check "exit 0 (was $status)" test "$status" = 0
}
digest() { sha256sum "$1" 2>/dev/null | cut -d' ' -f1; }
published() { cut -d' ' -f1 "$cache/v$1/$2-$suffix.sha256"; }
get() { curl -fsSL --retry 2 "$upstream/v$1/$2" -o "$cache/v$1/$2"; }
# is VERSION NAME...: exactly these files are installed, byte for byte.
is() {
    local v=$1 name have want; shift
    for name in "$@"; do
        check "$name is $v's, by the published SHA-256" test "$(digest "$H/.local/bin/$name")" = "$(published "$v" "$name")"
    done
    have=$(cd "$H" && find . -type f | sort | tr '\n' ' ')
    want=$(printf './.local/bin/%s\n' "$@" | sort | tr '\n' ' ')
    check "the home holds those files and nothing else ($have)" test "$have" = "$want"
}

command -v claude >/dev/null && PATH=/usr/bin:/bin command -v claude >/dev/null && { echo "claude is in /usr/bin or /bin" >&2; exit 2; }
echo "release $new, the one before $prev, script $script"

echo "== the pins against the published checksums"
mkdir -p "$cache/v$new" "$cache/v$prev"
for name in writfold writfold-agent writfold-crawl; do
    get "$new" "$name-$suffix.sha256" || { bad "download $name-$suffix.sha256 of $new"; exit 1; }
done
check "writfold pin" test "$(pin WRITFOLD_DEFAULT_SHA256)" = "$(published "$new" writfold)"
check "writfold-agent pin" test "$(pin WRITFOLD_DEFAULT_AGENT_SHA256)" = "$(published "$new" writfold-agent)"
check "writfold-crawl pin" test "$(pin WRITFOLD_DEFAULT_CRAWL_SHA256)" = "$(published "$new" writfold-crawl)"

echo "== fresh, downloading from GitHub"
home fresh; base=
install "$run/install.sh"
is "$new" writfold writfold-agent
check "writfold --version says $new" sh -c "'$H/.local/bin/writfold' --version | grep -qF '$new'"
check "writfold-agent --version says $new" sh -c "'$H/.local/bin/writfold-agent' --version | grep -qF '$new'"
says "then /login"
for name in writfold writfold-agent; do cp "$H/.local/bin/$name" "$cache/v$new/$name-$suffix"; done

echo "== again: already current, with a download address that answers nothing"
before=$(stat -c '%Y %i' "$H"/.local/bin/* | tr '\n' ' ')
base=http://127.0.0.1:9
install "$run/install.sh"
says "already installed"
check "no file was touched" test "$(stat -c '%Y %i' "$H"/.local/bin/* | tr '\n' ' ')" = "$before"

echo "== the release before, into the cache"
for name in writfold writfold-agent; do
    get "$prev" "$name-$suffix.sha256" || { bad "download $name's checksum of $prev (name the release before as the second argument)"; exit 1; }
    [ "$(digest "$cache/v$prev/$name-$suffix")" = "$(published "$prev" "$name")" ] \
        || get "$prev" "$name-$suffix" || { bad "download $name of $prev"; exit 1; }
done
python3 -I -u -m http.server 0 --bind 127.0.0.1 --directory "$cache" > "$run/server.log" 2>&1 &
server=$!
for _ in $(seq 50); do port=$(sed -n 's/.* port \([0-9]*\) .*/\1/p' "$run/server.log"); [ -n "$port" ] && break; sleep 0.1; done
[ -n "${port:-}" ] || { bad "the loopback server did not start"; exit 1; }
loopback=http://127.0.0.1:$port

echo "== update: $prev with the agent, then a plain run"
home update; base=$loopback
install "$run/install.sh" --version "$prev"
is "$prev" writfold writfold-agent
install "$run/install.sh"
is "$new" writfold writfold-agent

echo "== update: $prev as writfold alone, then a plain run"
home update-core; base=$loopback
install "$run/install.sh" --core --version "$prev"
is "$prev" writfold
install "$run/install.sh"
is "$new" writfold writfold-agent

echo "== --core"
home core; base=$loopback
install "$run/install.sh" --core
is "$new" writfold
says "writfold kb init"
git init -q "$H/project"
check "'writfold kb init' works there, as the end block says" \
    in_home sh -c "cd '$H/project' && '$H/.local/bin/writfold' kb init"

echo "== --agent, the old command"
home agent; base=$loopback
install "$run/install.sh" --agent
is "$new" writfold writfold-agent
says "--agent"
check "'writfold-agent --demo', as the site says, prints a transcript" \
    in_home "$H/.local/bin/writfold-agent" --demo --once

echo "== --dry-run, on an empty home and over the release before"
home dry; base=$loopback
install "$run/install.sh" --dry-run
says "v$new/"
says "nothing was downloaded and nothing was written"
check "the home is still empty" test -z "$(ls -A "$H")"
home dry-update; base=$loopback
install "$run/install.sh" --version "$prev"
install "$run/install.sh" --dry-run
says "nothing was downloaded and nothing was written"
is "$prev" writfold writfold-agent

echo
echo "$passed passed, $failed failed"
if [ "$failed" = 0 ]; then rm -rf "$run"; else echo "the throwaway homes are kept in $run"; exit 1; fi
