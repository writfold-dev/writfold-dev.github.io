#!/bin/sh
# The How it works story, run end to end: story-demo.sh DIR [OUT]
#
# Builds the demo repository `harbor` under DIR (which must not exist) and carries one
# run, "Batch ledger writes", through every page of How it works, in rail order. Prints
# each command shown on the site and what it printed. With OUT, also writes, per page,
# OUT/<page>.txt (the same text) and OUT/<page>.plan.txt (where the plan stood at the
# page's end), and OUT/checkpoint.md (the run's notes as the Checkpoints page shows them).
#
# Needs the release `writfold`, `git` and `cargo` on PATH (the unit gate runs
# `cargo test --locked` on a crate with no dependencies, so it works offline).
# The example files are read from story/ beside this script.
set -eu
EX=$(cd "$(dirname "$0")" && pwd)/story
DIR=$1; OUT=${2:-}
[ ! -e "$DIR" ] || { echo "refusing: $DIR exists" >&2; exit 1; }
mkdir -p "$DIR"; DIR=$(cd "$DIR" && pwd)
[ -z "$OUT" ] || { mkdir -p "$OUT"; OUT=$(cd "$OUT" && pwd); }

# Nothing of the caller's leaks in: its own HOME, Git identity and Writfold settings.
export CARGO_HOME="${CARGO_HOME:-$HOME/.cargo}" RUSTUP_HOME="${RUSTUP_HOME:-$HOME/.rustup}"
export GIT_AUTHOR_NAME=demo GIT_AUTHOR_EMAIL=demo@example.invalid
export GIT_COMMITTER_NAME=demo GIT_COMMITTER_EMAIL=demo@example.invalid
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
unset WRITFOLD_KB WRITFOLD_RECORD WRITFOLD_KB_REPOS WRITFOLD_SESSION

PAGE=setup
# page NAME: start a page. With OUT, first keep where the plan stood at the end of the
# page before (OUT/<page>.plan.txt), which the "run so far" strip on the site is drawn from.
snap() { [ -z "$OUT" ] || [ "$PAGE" = setup ] || writfold kb plan status > "$OUT/$PAGE.plan.txt" 2>&1 || true; }
page() { snap; PAGE=$1; printf '\n## %s\n' "$PAGE"; [ -z "$OUT" ] || : > "$OUT/$PAGE.txt"; }
emit() { if [ -n "$OUT" ]; then tee -a "$OUT/$PAGE.txt"; else cat; fi; }
# run 'COMMAND': print it as typed, run it, print what it printed and its exit status.
run() { { printf '$ %s\n' "$1"; s=0; eval "$1" 2>&1 || s=$?; [ "$s" -eq 0 ] || printf '[exit %s]\n' "$s"; } | emit; }
# quiet 'COMMAND': part of the story, shown on the site as a caption rather than a panel.
quiet() { eval "$1" >/dev/null 2>&1; }

# ---------------------------------------------------------------- the first machine
export HOME="$DIR/home"; mkdir -p "$HOME/src"
git init -q --bare -b main "$DIR/harbor.git"            # stands in for the shared remote

# The attached store: a Git repository of its own, with the URL the store file declares.
git init -q -b main "$HOME/src/harbor-scratch"
git -C "$HOME/src/harbor-scratch" remote add origin git@example.org:harbor/scratch.git

# The repository: code, policy files and an inventory of three assets.
git init -q -b main "$HOME/src/harbor"; cd "$HOME/src/harbor"
git remote add origin "$DIR/harbor.git"
cp -R "$EX/harbor/." .
quiet 'writfold kb init'
quiet 'writfold kb record asset harbor-api --kind service --name "Harbor billing API" --owner team-harbor --locator https://harbor.example/api'
quiet 'writfold kb record asset harbor-worker --kind service --name "Harbor ledger worker" --owner team-harbor --locator https://harbor.example/worker'
quiet 'writfold kb record asset harbor-db --kind database --name "Harbor ledger database" --owner team-harbor'
quiet 'writfold kb record link depends-on harbor-api harbor-worker'
quiet 'writfold kb record link depends-on harbor-worker harbor-db'
quiet 'writfold kb status harbor-api --set active'
quiet 'writfold kb status harbor-worker --set active'
quiet 'writfold kb status harbor-worker --set deprecated'
git add -A && git commit -qm "harbor: code, policy and inventory" && git push -q -u origin main

page overview
run 'git ls-files'
run 'writfold kb lint'
# The plugin exports the session's ID; here it is set by hand.
export WRITFOLD_SESSION=session-a
run 'writfold kb checkpoint --new-run --project harbor \
    --task "Batch ledger writes" \
    --note "harbor-api will write the ledger itself, 500 rows a transaction. Then retire harbor-worker."'
RUN=$(ls runs)

page gates
run 'writfold kb policy --paths unit'
run 'writfold kb gate run unit'
run 'writfold kb gate status'

page plans
run 'writfold kb plan set change'
run 'writfold kb plan advance'

page policy
run 'writfold kb gate waive research \
    --reason "no time" --by agent'
run 'writfold kb plan skip \
    --reason "no time" --by agent'
run 'writfold kb gate attest research --by agent \
    --statement "Read docs/research/batch-writes.md: the invoice export is the precedent."'
run 'writfold kb plan advance'
run 'writfold kb policy'

page skills
# The agent makes the change: one constant.
sed -i 's/BATCH: usize = 1;/BATCH: usize = 500;/' src/ledger.rs
run 'git diff --stat'
run 'writfold kb plan use review'
run 'writfold kb plan use review'
run 'writfold kb plan advance'
run 'writfold kb gate attest findings --by agent \
    --statement "Read the diff: one constant changes; the test covers a partial last batch. No findings."'
run 'writfold kb plan advance'

page guards
run 'writfold kb guard status'
run "writfold kb guard check --kind shell --command 'git commit -am \"batch ledger writes\"'"
run 'writfold kb gate run unit'
run "writfold kb guard check --kind shell --command 'git commit -am \"batch ledger writes\"'"
run 'writfold kb plan advance'

page delivery
cp "$EX/drafts/commit-message.txt" "$HOME/msg.txt"
run 'writfold kb deliver modes commit-message'
run 'writfold kb deliver prepare --mode commit-message --from ~/msg.txt'
CAND=$(ls -d runs/"$RUN"/deliveries/*)/candidate.md
run 'writfold kb deliver check'
# Repair the draft where the check pointed: line 5 names a ticket.
sed -i 's/^Closes OPS-412\.$/harbor-worker is no longer on the write path./' "$CAND"
run 'writfold kb deliver check'
run "git add -A && git commit -q -F $CAND && git log --oneline"
run 'writfold kb deliver posted --ref "$(git rev-parse --short HEAD)" --by agent'
run 'writfold kb plan advance'

page ladder
run 'writfold kb vocab'
run 'writfold kb record link depends-on harbor-db harbor-api'
run "writfold kb find --where 'is:workload in:depends-on'"
run 'writfold kb path harbor-api harbor-db'
run 'writfold kb vocab next harbor-worker'
run 'writfold kb status harbor-worker --set retired'
run 'writfold kb gate run decommission --record harbor-worker'
run "writfold kb find --where 'out:depends-on=harbor-worker !state:retired'"

page sessions
# A second agent session starts another task in the same clone.
run 'WRITFOLD_SESSION=session-b writfold kb checkpoint --new-run --project harbor \
    --task "Rotate the signing key" --note "start"'
run 'writfold kb runs --open'
run 'writfold kb guard status'
run 'WRITFOLD_SESSION=session-b writfold kb guard status'
# A reviewer's session joins the first run.
run "WRITFOLD_SESSION=session-c writfold kb resume $RUN --here"

page stores
run 'writfold kb repos'
# What the run made, kept in the store: commit it there first.
cp -R "$EX/harbor-scratch/." "$HOME/src/harbor-scratch/"
run 'git -C ~/src/harbor-scratch add -A && git -C ~/src/harbor-scratch commit -qm "replay timing" && git -C ~/src/harbor-scratch rev-parse HEAD'
REV=$(git -C "$HOME/src/harbor-scratch" rev-parse HEAD)
run "writfold kb checkpoint --note \"Replay timed at both batch sizes.\" \\
    --artifact scratch@$REV:replay/timing.txt"
# Tidying the store moves the file; the citation is judged at the commit it names.
run 'git -C ~/src/harbor-scratch mv replay archive && git -C ~/src/harbor-scratch commit -qm "tidy"'
run 'writfold kb resume'

page checkpoints
run 'writfold kb checkpoint \
    --note "Committed. harbor-worker cannot retire yet: harbor-api still depends on it. Next, after the rollout: drop that link, run decommission, retire the worker, advance."'
run "cat runs/$RUN/checkpoint.md"
[ -z "$OUT" ] || cp "runs/$RUN/checkpoint.md" "$OUT/checkpoint.md"
run 'git add -A && git commit -qm "batch writes: the run so far" && git push -q'

# ---------------------------------------------------------------- another machine
export HOME="$DIR/home2"; mkdir -p "$HOME/src"; cd "$HOME/src"
export WRITFOLD_SESSION=session-d
run "git clone -q $DIR/harbor.git && cd harbor"
cd "$HOME/src/harbor"
run 'writfold kb runs --open'
run "writfold kb resume $RUN --here"
run 'writfold kb repos'
# The rollout is done: harbor-api no longer calls the worker.
run 'git rm -q inventory/relationships/depends-on__harbor-api__harbor-worker.json'
run 'writfold kb record link depends-on harbor-api harbor-db'
run 'writfold kb gate run decommission --record harbor-worker'
run 'writfold kb status harbor-worker --set retired'
run 'writfold kb plan advance'
run 'git add -A && git commit -qm "retire harbor-worker" && git push -q'

page tree
run 'git ls-files'
snap
