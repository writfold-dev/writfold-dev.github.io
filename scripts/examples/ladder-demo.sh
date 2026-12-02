#!/bin/sh
# The ladder section of how.html, run end to end: ladder-demo.sh DIR (DIR must not exist).
# Needs the release `writfold` and `git` on PATH. Prints each command shown and its output.
set -eu
EX=$(cd "$(dirname "$0")" && pwd)
DIR=$1; [ ! -e "$DIR" ] || { echo "refusing: $DIR exists" >&2; exit 1; }
export GIT_AUTHOR_NAME=demo GIT_AUTHOR_EMAIL=demo@example.invalid
export GIT_COMMITTER_NAME=demo GIT_COMMITTER_EMAIL=demo@example.invalid
unset WRITFOLD_KB WRITFOLD_SESSION WRITFOLD_RECORD
show() { printf '$ %s\n' "$*"; "$@" 2>&1 || true; }
git init -q -b main "$DIR" && cd "$DIR" && writfold kb init >/dev/null
V=.writfold/vocabulary
mkdir -p $V/kinds $V/relations $V/lifecycles .writfold/gates
cp "$EX/service-kind.toml" $V/kinds/service.toml
cp "$EX/service-lifecycle.toml" $V/lifecycles/service.toml
cp "$EX/decommission.toml" .writfold/gates/decommission.toml
cat > $V/kinds/workload.toml <<'T'
schema = "writfold-asset-kind/1"
kind = "workload"
description = "Anything that runs"
required = ["owner"]
T
cat > $V/kinds/database.toml <<'T'
schema = "writfold-asset-kind/1"
kind = "database"
description = "A store of records"
is_a = "workload"
T
cat > $V/relations/depends-on.toml <<'T'
schema = "writfold-relation/1"
relation = "depends-on"
description = "A service needs another workload to work"
from = ["service"]
to = ["workload"]
T
writfold kb record asset harbor-api --kind service --name "Harbor billing API" \
  --owner team-harbor --locator https://harbor.example/api >/dev/null
writfold kb record asset harbor-worker --kind service --name "Harbor worker" \
  --owner team-harbor --locator https://harbor.example/worker >/dev/null
writfold kb record asset harbor-db --kind database --name "Harbor ledger" --owner team-harbor >/dev/null
writfold kb record link depends-on harbor-api harbor-worker >/dev/null
writfold kb record link depends-on harbor-worker harbor-db >/dev/null
writfold kb status harbor-worker --set active >/dev/null
writfold kb status harbor-worker --set deprecated >/dev/null
writfold kb checkpoint --new-run --project harbor --task "Retire the worker" --note "start" >/dev/null
git add -A && git commit -qm demo
echo "## 1"
show writfold kb record asset harbor-cron --kind service --name "Harbor cron" --owner team-harbor
echo "## 2"
show writfold kb find --where 'is:workload in:depends-on'
show writfold kb path harbor-api harbor-db
echo "## 3"
show writfold kb status harbor-worker --set retired
show writfold kb gate run decommission --record harbor-worker
show writfold kb find --where 'out:depends-on=harbor-worker !state:retired'
