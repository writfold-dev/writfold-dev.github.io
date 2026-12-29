#!/bin/sh
# The Quickstart journey, run end to end: story-demo.sh DIR [OUT]
#
# Builds the demo repository `harbor` under DIR (which must not exist) and carries one
# run, "Batch ledger writes", through the five beats of /quickstart.html: install and
# start, recover knowledge, plan and check, hand over, reflect. Prints each command the
# page shows and what it printed. With OUT, also writes OUT/<beat>.txt (the same text),
# OUT/version.txt (the binary that printed it) and OUT/checkpoint.md (the run's notes).
#
# Needs the release `writfold`, `git` and `cargo` on PATH (the unit gate runs
# `cargo test --locked` on a crate with no dependencies, so it works offline).
# The example files are read from story/harbor/ beside this script; the installer is
# the site's own install.sh, run with --dry-run (it downloads and writes nothing).
set -eu
HERE=$(cd "$(dirname "$0")" && pwd)
EX=$HERE/story; SITE=$(cd "$HERE/../.." && pwd)
DIR=$1; OUT=${2:-}
[ ! -e "$DIR" ] || { echo "refusing: $DIR exists" >&2; exit 1; }
mkdir -p "$DIR"; DIR=$(cd "$DIR" && pwd)
[ -z "$OUT" ] || { mkdir -p "$OUT"; OUT=$(cd "$OUT" && pwd); writfold --version > "$OUT/version.txt"; }

# Nothing of the caller's leaks in: its own HOME, Git identity and Writfold settings.
export CARGO_HOME="${CARGO_HOME:-$HOME/.cargo}" RUSTUP_HOME="${RUSTUP_HOME:-$HOME/.rustup}"
export GIT_AUTHOR_NAME=demo GIT_AUTHOR_EMAIL=demo@example.invalid
export GIT_COMMITTER_NAME=demo GIT_COMMITTER_EMAIL=demo@example.invalid
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
unset WRITFOLD_KB WRITFOLD_RECORD WRITFOLD_KB_REPOS WRITFOLD_SESSION CLAUDE_CONFIG_DIR

BEAT=setup
beat() { BEAT=$1; printf '\n## %s\n' "$BEAT"; [ -z "$OUT" ] || : > "$OUT/$BEAT.txt"; }
emit() { if [ -n "$OUT" ]; then tee -a "$OUT/$BEAT.txt"; else cat; fi; }
# run 'COMMAND': print it as typed, run it, print what it printed and its exit status.
run() { { printf '$ %s\n' "$1"; s=0; eval "$1" 2>&1 || s=$?; [ "$s" -eq 0 ] || printf '[exit %s]\n' "$s"; } | emit; }
# quiet 'COMMAND': part of the story, told on the page in words rather than a panel.
quiet() { eval "$1" >/dev/null 2>&1; }

# ---------------------------------------------------------------- the first machine
export HOME="$DIR/home"; mkdir -p "$HOME/src"
git init -q --bare -b main "$DIR/harbor.git"            # stands in for the shared remote
cp "$SITE/install.sh" "$HOME/install.sh"

beat install
cd "$HOME"
run 'sh install.sh --dry-run'
# harbor: a small Rust service with its policy files beside the code.
git init -q -b main "$HOME/src/harbor"; cd "$HOME/src/harbor"
git remote add origin "$DIR/harbor.git"
cp -R "$EX/harbor/." .
quiet 'git add -A && git commit -qm "harbor: code and policy"'
run 'writfold kb init'
writfold kb lint >/dev/null                             # the repository's files read clean

# The project's past, written by the demo: a decision citing two lines of the code,
# accepted in review, and a later commit that moved those lines.
export WRITFOLD_KB_REPOS="$HOME/src"
quiet 'git add -A && git commit -qm "harbor: start a knowledge base"'
TOKEN=$(writfold kb cite make harbor src/ledger.rs 3-4 | grep -o '⟦cite[^⟧]*⟧')
quiet "writfold kb record decision --project harbor --title 'Batch ledger writes' --target-source harbor \
    --context 'The worker writes the ledger one row per transaction.' \
    --change 'harbor-api writes the ledger itself, BATCH rows a transaction.' \
    --why 'One transaction per 500 rows keeps replay under a minute.' \
    --evidence 'The batch size: $TOKEN'"
DEC=$(ls proposals/decision)
python3 - "proposals/decision/$DEC/proposal.md" <<'PY'
import sys
p = sys.argv[1]; t = open(p, encoding="utf-8").read()
for head, body in [
    ("Research", "Replay timed at 1 and at 500 rows a transaction."),
    ("Alternatives considered", "- Keep the worker and batch inside it.\n- Batch 100 rows."),
    ("Acceptance gates", "| id | when | claim | check | by |\n|---|---|---|---|---|\n"
                         "| unit | before commit | every row is written | cargo test | agent |")]:
    t = t.replace(f"## {head}\n\n\n", f"## {head}\n\n{body}\n", 1)
open(p, "w", encoding="utf-8").write(t)
PY
quiet "writfold kb status decision/$DEC --set proposed --by agent"
quiet "writfold kb status decision/$DEC --set accepted --by api-review"
quiet 'git add -A && git commit -qm "decision: batch ledger writes"'
sed -i '1a //! Owned by team-harbor.\n' src/ledger.rs
quiet 'git commit -qam "ledger: name the owner" && git push -q -u origin main && git remote set-head origin -a'

beat recover
run 'writfold kb brief'
run 'writfold kb stale'
run 'writfold kb why "batch writes"'

beat plan
# The plugin exports the session's ID; here it is set by hand.
export WRITFOLD_SESSION=session-a
run 'writfold kb checkpoint --new-run --project harbor --task "Batch ledger writes" \
    --note "harbor-api writes the ledger itself, 500 rows a transaction."'
RUN_DIR=$(find runs -maxdepth 2 -type d -name 'run-*' | head -n 1)
RUN=$(basename "$RUN_DIR")
run 'writfold kb plan set change'
# The agent makes the change: one constant.
sed -i 's/BATCH: usize = 1;/BATCH: usize = 500;/' src/ledger.rs
run 'writfold kb gate run unit'
run 'writfold kb gate status'
run 'writfold kb plan advance'

beat handover
run 'writfold kb checkpoint --note "Batched at 500 and tested. Next: reflect, then close."'
run 'git add -A && git commit -qm "batch ledger writes" && git push -q'
if [ -n "$OUT" ]; then
    if [ -f "$RUN_DIR/checkpoint.md" ]; then
        cp "$RUN_DIR/checkpoint.md" "$OUT/checkpoint.md"
    else
        cat "$RUN_DIR/checkpoints/"*.md > "$OUT/checkpoint.md"
    fi
fi

# ---------------------------------------------------------------- another machine
export HOME="$DIR/home2" WRITFOLD_SESSION=session-b; mkdir -p "$HOME/src"; cd "$HOME/src"
export WRITFOLD_KB_REPOS="$HOME/src"
run "git clone -q $DIR/harbor.git && cd harbor"
cd "$HOME/src/harbor"
run "writfold kb resume $RUN --here"

beat reflect
run 'writfold kb checkpoint --note "reflection: replay timing is not checked."'
run 'writfold kb propose ticket HBR-131 --title "Check replay time in CI" --summary "Batching was chosen to keep replay under a minute; nothing checks that."'
run 'writfold kb gate run reflected'
run 'writfold kb plan advance'
run 'git add -A && git commit -qm "batch ledger writes: reflected" && git push -q'
