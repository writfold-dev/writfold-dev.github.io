#!/usr/bin/env bash
# Test of the tests (#1157): break each of RFC Laws L1..L15 on purpose in a
# temporary copy of install.sh and verify that its check in test_install.sh
# fails.
set -eu

HERE="$(cd "$(dirname "$0")" && pwd)"
SRC="$HERE/../../install.sh"
RUNNER="$HERE/../test_install.sh"
WORK="$(mktemp -d /tmp/wit-mutants.XXXXXX)"
trap 'rm -rf "$WORK"' EXIT

passed=0
failed=0

mutate_and_check() {
    local law="$1" only="$2" py_expr="$3"
    local mutant="$WORK/$law.sh"
    python3 - "$SRC" "$mutant" "$py_expr" <<'PY'
import sys
src, dst, expr = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(src, "r", encoding="utf-8").read()
ns = {"text": text}
exec(expr, ns)
new_text = ns["text"]
if new_text == text:
    raise SystemExit(f"mutant did not change {src}")
open(dst, "w", encoding="utf-8").write(new_text)
PY
    if TEST_SRC="$mutant" SHELLS=dash ONLY="$only" bash "$RUNNER" >"$WORK/$law.out" 2>&1; then
        printf 'FAIL  %-4s (%s): mutant unexpectedly PASSED\n' "$law" "$only"
        failed=$((failed + 1))
    else
        printf 'ok    %-4s (%s): mutant caught\n' "$law" "$only"
        passed=$((passed + 1))
    fi
}

# L1: skip SHA-256 verification mismatch refusal.
mutate_and_check L1 t_checksum \
    'text = text.replace("if [ \"$actual\" != \"$wanted\" ] || [ \"$actual\" != \"$expected\" ]; then", "if false; then", 1)'

# L2: do not hold INT during renames so an interrupt can split a release.
mutate_and_check L2 t_interrupt \
    'text = text.replace("trap '\''held=130'\'' INT", ":", 1).replace("trap '\'''\'' INT HUP TERM; exec mv", "exec mv", 1)'

# L3: touch an extra unannounced file in HOME during install.
mutate_and_check L3 t_law_l3_table \
    'text = text.replace("placed=yes", "placed=yes; : >\"$HOME/.unplanned\"", 1)'

# L4: ignore --yes and still invoke choose on a terminal.
mutate_and_check L4 t_no_question \
    'text = text.replace("elif [ \"$assume_yes\" = yes ]; then", "elif false; then", 1)'

# L5: act on unoffered ids returned by choose instead of ignoring them.
mutate_and_check L5 t_choose \
    'text = text.replace("case \" $offered \" in", "case \" plugin crawl path bogus \" in", 1)'

# L6: unconditionally append to ~/.bashrc even when PATH was not ticked.
mutate_and_check L6 t_path_row \
    'text = text.replace("show_done() {", "show_done() {\n    echo \"# mutated\" >>\"$HOME/.bashrc\"", 1)'

# L7: call claude unconditionally on every fresh install.
mutate_and_check L7 t_fresh \
    'text = text.replace("plugin_added=no; crawl_added=no; path_added=no", "plugin_added=no; crawl_added=no; path_added=no; run_plugin forced", 1)'

# L8: offer the optional list even on updates.
mutate_and_check L8 t_update \
    'text = text.replace("if [ \"$mode\" = fresh ]; then", "if true; then", 1).replace("if [ \"$mode\" != fresh ] || [ -z \"$offered\" ]; then", "if [ -z \"$offered\" ]; then", 1)'

# L9: always re-download even when already up to date.
mutate_and_check L9 t_current \
    'text = text.replace("up_to_date() {", "up_to_date() {\n    return 1", 1)'

# L10: print an extra row only when stdout is a terminal.
mutate_and_check L10 t_same_rows \
    'text = text.replace("show_plan() {", "show_plan() {\n    [ \"$out_tty\" != yes ] || sub \"$C_DIM\" \"tty-only extra row\"", 1)'

# L11: emit ANSI colour escapes even without a terminal.
mutate_and_check L11 t_fresh \
    'text = text.replace("if [ \"$out_tty\" = yes ] && [ -z \"${NO_COLOR:-}\" ] && [ \"${TERM:-}\" != dumb ]; then", "if true; then", 1)'

# L12: execute a write at top level before main() so a cut download writes.
mutate_and_check L12 t_cut_short \
    'text = text.replace("set -eu", "set -eu\nmkdir -p \"$HOME/.local\"", 1)'

# L13: call stty -echo (changing terminal mode).
mutate_and_check L13 t_static \
    'text = text.replace("width=80", "width=80\n    stty -echo </dev/tty 2>/dev/null || true", 1)'

# L14: invoke sudo.
mutate_and_check L14 t_static \
    'text = text.replace("check_folder() {", "check_folder() {\n    sudo true || true", 1)'

# L15: ignore terminal width and format for 120 columns.
mutate_and_check L15 t_narrow \
    'text = text.replace("width=\"$size\"", "width=120", 1)'

printf '\nmutants: %d caught, %d escaped\n' "$passed" "$failed"
[ "$failed" -eq 0 ]
