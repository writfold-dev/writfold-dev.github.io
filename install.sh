#!/bin/sh
# Writfold installer.
#
#   curl -fsSL https://writfold.dev/install.sh | sh
#   curl -fsSL https://writfold.dev/install.sh | sh -s -- --dry-run
#   curl -fsSL https://writfold.dev/install.sh | sh -s -- --core
#   curl -fsSL https://writfold.dev/install.sh | sh -s -- --help
#
# It installs `writfold`, the command you type, and `writfold-agent`, the
# coding agent it starts (with --core, `writfold` alone), into ~/.local/bin.
# What main() does, in order:
#   1. setup_screen   how to print: colour, glyphs, width (reads only)
#   2. read_flags     the options and the environment
#   3. check_system   Linux x86_64, a downloader, a SHA-256 tool
#   4. choose_files   the folder, and which files this run installs
#   5. show_plan      what will be installed, before the first request
#   6. check_space    room on the disks, before the first request
#   7. fetch_files    download into a new temporary folder; the length and
#                     the SHA-256 of each file must match before anything is
#                     installed
#   8. stage_files    write each beside its place and run it with --version
#   9. place_files    rename them into place (signals are held meanwhile)
#  10. optional_step  on a fresh install on a terminal, one list of optional
#                     things, drawn by `writfold-agent choose`; nothing in it
#                     is done unless you tick it
#  11. show_done      where it is, and the one next step
#
# It never uses sudo, never edits shell startup files, reads no key, sets no
# terminal mode, and writes nothing under Claude Code's folder itself: the
# plugin step runs the `claude` command, and only if you tick its row or pass
# --plugin.
# --dry-run lists every address and path without touching any of them.
#
# Everything runs from main(), called on the last line, so a download that
# is cut short defines functions and then stops without running anything.

set -eu

# The release installed by default, with the SHA-256 and the length in bytes
# of each file. The website's release step rewrites these seven lines together
# (see the release notes for the site).
WRITFOLD_DEFAULT_VERSION="0.6.0-dev.90"
WRITFOLD_DEFAULT_SHA256="16138cee9419a2fa746588eeee06a518d94c5028dd6f06034c117043b871ae27"
WRITFOLD_DEFAULT_AGENT_SHA256="22ccda30be4616c432ec17a67c91277916ed92de786b3ec771ef2b862ef60b06"
WRITFOLD_DEFAULT_CRAWL_SHA256="bedf1cb96e5d715e5bc1db5b280883e4b6e940bfddc955ebda2bc37d305b7741"
WRITFOLD_DEFAULT_SIZE="12090224"
WRITFOLD_DEFAULT_AGENT_SIZE="17665200"
WRITFOLD_DEFAULT_CRAWL_SIZE="3068656"

REPO="writfold-dev/writfold"
PLATFORM_SUFFIX="x86_64-linux-musl"
MARKETPLACE_CMD="claude plugin marketplace add writfold-dev/writfold"
PLUGIN_CMD="claude plugin install writfold@writfold"

# ---- The screen ----------------------------------------------------------

setup_screen() {
    out_tty=no; live=no; line_open=no
    if [ -t 1 ]; then
        out_tty=yes
        [ "${TERM:-}" = dumb ] || live=yes
    fi

    C_HOST="" C_BOLD="" C_DIM="" C_FAINT="" C_GOOD="" C_BAD="" C_WARN="" C_AMBER="" C_OFF=""
    if [ "$out_tty" = yes ] && [ -z "${NO_COLOR:-}" ] && [ "${TERM:-}" != dumb ]; then
        esc="$(printf '\033')"
        case "${COLORTERM:-}" in
            truecolor|24bit)
                C_HOST="${esc}[22;38;2;169;180;244m" C_DIM="${esc}[22;38;2;145;141;132m"
                C_FAINT="${esc}[22;38;2;102;98;91m" C_GOOD="${esc}[22;38;2;93;187;116m"
                C_BAD="${esc}[22;38;2;255;107;128m" C_WARN="${esc}[22;38;2;229;180;84m"
                C_AMBER="${esc}[22;38;2;232;185;138m" ;;
            *)
                C_HOST="${esc}[22;94m" C_DIM="${esc}[22;90m" C_FAINT="${esc}[22;90m"
                C_GOOD="${esc}[22;32m" C_BAD="${esc}[22;91m" C_WARN="${esc}[22;93m"
                C_AMBER="${esc}[22;33m" ;;
        esac
        C_BOLD="${esc}[1;39m" C_OFF="${esc}[0m"
    fi

    G_HEAD="◆" G_FILE="●" G_SUB="⎿" G_NO="✗" SEP="·" ELL="…" ARROW="→"
    locale_name="${LC_ALL:-${LC_CTYPE:-${LANG:-}}}"
    case "$locale_name" in
        ""|*[Uu][Tt][Ff]8*|*[Uu][Tt][Ff]-8*) plain_glyphs=no ;;
        *) plain_glyphs=yes ;;
    esac
    [ "${WRITFOLD_ASCII:-}" != 1 ] || plain_glyphs=yes
    if [ "$plain_glyphs" = yes ]; then
        G_HEAD="+" G_FILE="*" G_SUB="|" G_NO="x" SEP="-" ELL="~" ARROW="->"
    fi

    # `stty size` only reads; no terminal mode is ever set.
    width=80
    if [ "$out_tty" = yes ]; then
        size="$( (stty size </dev/tty) 2>/dev/null || true)"
        size="${size##* }"
        case "$size" in
            ""|0|*[!0-9]*) ;;
            *) width="$size" ;;
        esac
    fi
    # NB stands for a space that a row is never broken at.
    NB="$(printf '\001')"
}

# TEXT with its spaces made unbreakable: a command is never cut.
nb() {
    printf '%s' "$1" | tr ' ' '\001'
}

# TEXT without control characters, for words that came from outside.
clean() {
    printf '%s' "$1" | tr -d '\000-\037\177'
}

# row PLAIN_PREFIX PAINTED_PREFIX INDENT COLOUR BODY: one row, wrapped by
# word; what does not fit goes on INDENT cells in.
row() {
    case "$5" in
        *"$NB"*) ;;
        *)
            # Bytes are never fewer than cells, so this row fits as it is.
            if [ $((${#1} + ${#5})) -le "$width" ]; then
                printf '%s%s%s%s\n' "$2" "$4" "$5" "${4:+$C_OFF}"
                return 0
            fi ;;
    esac
    row_first="$2"
    HEAD_TEXT="$1" BODY="$5" LC_ALL=C awk -v width="$width" -v indent="$3" '
        function cells(s) { gsub(/[\200-\277]/, "", s); return length(s) }
        function out(s) { sub(/ +$/, "", s); gsub(/\001/, " ", s); print s }
        BEGIN {
            count = split(ENVIRON["BODY"], word, "[ ]")
            room = width - cells(ENVIRON["HEAD_TEXT"])
            line = word[1]
            for (i = 2; i <= count; i++) {
                if (cells(line) + 1 + cells(word[i]) > room && line ~ /[^ ]/) {
                    if (word[i] == "") continue
                    out(line); line = word[i]; room = width - indent
                } else line = line " " word[i]
            }
            out(line)
        }' </dev/null | while IFS= read -r piece; do
        printf '%s%s%s%s\n' "$row_first" "$4" "$piece" "${4:+$C_OFF}"
        row_first="$(printf "%${3}s" "")"
    done
}

blank() {
    printf '\n'
}

# head_row NAME VERSION SUFFIX: the installer's own voice.
head_row() {
    row "$G_HEAD $1$2" "$C_HOST$G_HEAD$C_OFF $C_BOLD$1$C_OFF$2" 2 "$C_DIM" "$3"
    headed=yes
}

# sub COLOUR TEXT: a row under a head.
sub() {
    row "  $G_SUB " "  $C_FAINT$G_SUB$C_OFF " 4 "$1" "$2"
}

# more COLOUR TEXT: a further row under a head.
more() {
    row "    " "    " 4 "$1" "$2"
}

next_row() {
    row "    " "    " 4 "$C_WARN" "next: $1"
}

# file_row COLOUR NAME TEXT_COLOUR TEXT: one file as it is checked. A row
# that is still arriving is rewritten by the next one, from its left edge.
file_row() {
    pad="$(printf '%-17s' "$2")"
    end_live
    row "$G_FILE $pad" "$1$G_FILE$C_OFF $C_BOLD$2$C_OFF${pad#"$2"}" 4 "$3" "$4"
}

# arriving_row NAME WORD: the one row that is rewritten, on a terminal.
arriving_row() {
    [ "$live" = yes ] || return 0
    pad="$(printf '%-17s' "$1")"
    printf '%s %s%s%s%s' "$C_AMBER$G_FILE$C_OFF" "$C_BOLD$1$C_OFF" "${pad#"$1"}" "$C_DIM$2" "$C_OFF"
    live_cells=$((2 + ${#pad} + ${#2}))
    line_open=yes
}

end_live() {
    [ "$line_open" = yes ] || return 0
    printf '\r%*s\r' "$live_cells" ""
    line_open=no
}

# A path as it is shown: under the home folder, with ~.
# shellcheck disable=SC2088 # the ~ is for the reader, not for the shell
short() {
    if [ -n "${HOME:-}" ]; then
        case "$1" in
            "$HOME"/*) printf '~/%s' "${1#"$HOME"/}"; return 0 ;;
        esac
    fi
    printf '%s' "$1"
}

# The first and last four characters of a checksum.
ends() {
    printf '%.4s%s%s' "$1" "$ELL" "${1#"${1%????}"}"
}

count_word() {
    case "$1" in
        1) printf 'one' ;;
        2) printf 'two' ;;
        *) printf 'three' ;;
    esac
}

files_word() {
    case "$1" in
        1) printf '1 file' ;;
        *) printf '%s files' "$1" ;;
    esac
}

# ---- Refusals and interrupts ---------------------------------------------

# refuse WHAT NEXT FACT...: why nothing (more) was done, what was left as it
# was, and one next step. Exit 1.
refuse() {
    what="$1"; then_do="$2"; shift 2
    [ ! -t 1 ] || [ -t 2 ] || C_OFF="" C_HOST="" C_BOLD="" C_DIM="" C_FAINT="" C_BAD="" C_WARN=""
    {
        [ "$line_open" != yes ] || { blank; line_open=no; }
        [ "$headed" = yes ] || head_row "Writfold" " ${head_version:-$WRITFOLD_DEFAULT_VERSION}" " $SEP install"
        sub "$C_BAD" "$G_NO not installed: $what"
        for fact in "$@"; do
            fact_row "$fact"
        done
        next_row "$then_do"
    } >&2
    exit 1
}

# One fact of a refusal; what only explains it is dim.
fact_row() {
    case "$1" in
        "") ;;
        "expected  "*|"received  "*)
            # A checksum is never cut: a narrow terminal has it on its own row.
            if [ $((14 + 64)) -le "$width" ]; then
                row "    ${1%%  *}  " "    $C_DIM${1%%  *}$C_OFF  " 4 "" "${1#*  }"
            else
                more "$C_DIM" "${1%%  *}"
                more "" "${1#*  }"
            fi ;;
        "expected is "*|http*|"nothing was downloaded"*) more "$C_DIM" "$1" ;;
        *) more "" "$1" ;;
    esac
}

# Refused before anything was requested or written.
refuse_early() {
    refuse "$1" "$2" "${3:-}" "nothing was downloaded and nothing was written"
}

# What a refusal leaves; only the crawler is fetched once Writfold is there.
as_it_was() {
    if [ "$placed" = yes ]; then
        printf 'Writfold is installed, and the crawler was not added'
    else
        printf 'nothing was installed: %s is as it was' "$(short "$install_dir")"
    fi
}

# The same, where the download itself is wrong.
keep_out() {
    if [ "$placed" = yes ]; then
        printf '%s; the download is deleted. Do not install this file by hand.' "$(as_it_was)"
    else
        printf 'nothing was installed, and the downloads are deleted. Do not install this file by hand.'
    fi
}

on_signal() {
    trap '' INT HUP TERM
    [ "$line_open" != yes ] && [ "$out_tty" != yes ] || blank
    line_open=no
    who="stopped by you"
    [ "$1" = 130 ] || who="stopped"
    case "$stage" in
        start) sub "$C_AMBER" "$who $SEP nothing was installed $SEP nothing was written" ;;
        install) sub "$C_AMBER" "$who $SEP nothing was installed $SEP the downloads are deleted $SEP $(short "$install_dir") is as it was" ;;
        extra) sub "$C_AMBER" "$who $SEP Writfold is installed $SEP the crawler was not added $SEP the downloads are deleted" ;;
        plugin)
            sub "$C_AMBER" "$who $SEP Writfold is installed $SEP to add the plugin, run:"
            more "" "$(nb "$MARKETPLACE_CMD")"
            more "" "$(nb "$PLUGIN_CMD")" ;;
        *) sub "$C_AMBER" "$who $SEP Writfold is installed $SEP nothing optional was added" ;;
    esac
    exit "$1"
}

# shellcheck disable=SC2329 # run by the EXIT trap
cleanup() {
    [ -n "$TMP_DIR" ] || return 0
    # Staged files are listed in $TMP_DIR/staged, one path per line.
    if [ -f "$TMP_DIR/staged" ]; then
        while IFS= read -r staged_file; do
            [ -z "$staged_file" ] || rm -f "$staged_file"
        done <"$TMP_DIR/staged"
    fi
    # Folders this run made for files that were never placed, deepest first.
    if [ "$placed" = no ] && [ -f "$TMP_DIR/made" ]; then
        while IFS= read -r made_dir; do
            rmdir "$made_dir" 2>/dev/null || true
        done <"$TMP_DIR/made"
    fi
    rm -rf "$TMP_DIR"
}

make_tmp() {
    [ -z "$TMP_DIR" ] || return 0
    tmp_root="${TMPDIR:-/tmp}"
    TMP_DIR="$(mktemp -d "${tmp_root%/}/writfold-install.XXXXXX" 2>/dev/null)" || {
        TMP_DIR=""
        refuse_early "could not create a temporary folder in $(short "$tmp_root")" \
            "free some space there, or set TMPDIR to a folder you can write"
    }
}

# ---- Options -------------------------------------------------------------

usage() {
    cat <<EOF
Writfold installer (Linux x86_64, including WSL2)

  curl -fsSL https://writfold.dev/install.sh | sh

installs writfold, the command you type, and writfold-agent, the coding
agent it starts. Run it again to update.

Options (after: ... | sh -s --)
  --dry-run        List every address and path, and touch nothing.
  --core           Only writfold: the project memory and the hooks for
                   Claude Code, without the coding agent.
  --crawl          Also writfold-crawl, the crawler.
  --plugin         Also the Claude Code plugin, without the list.
  --no-plugin      Neither add the plugin nor offer it.
  --yes            Show no list.
  --version V      Release V instead of $WRITFOLD_DEFAULT_VERSION.
  --prefix DIR     Put the files in DIR. Default: \$HOME/.local/bin
  --help           Show this help.

Still taken:
  --agent          The agent is part of every install; this changes nothing.

Environment:
  WRITFOLD_CORE=1, WRITFOLD_CRAWL=1   The same as --core and --crawl.
  WRITFOLD_VERSION, WRITFOLD_INSTALL_DIR
                                      The same as --version and --prefix.
  WRITFOLD_DOWNLOAD_BASE              A mirror, instead of
                   https://github.com/$REPO/releases/download
  NO_COLOR, WRITFOLD_ASCII=1          No colour; plain ASCII.

The plugin step makes Claude Code write under its own folder
(\$CLAUDE_CONFIG_DIR, else ~/.claude). A first install on a terminal ends
with a list of optional things, each unticked; without one, nothing is added
unless its option is given.
EOF
}

is_yes() {
    case "$1" in
        1|yes|true) return 0 ;;
    esac
    return 1
}

bad_option() {
    refuse_early "$1" "add -s -- --help to the command to see the options"
}

read_flags() {
    version="${WRITFOLD_VERSION:-}"
    install_dir="${WRITFOLD_INSTALL_DIR:-}"
    base="${WRITFOLD_DOWNLOAD_BASE:-https://github.com/$REPO/releases/download}"
    plugin=ask; assume_yes=no; dry_run=no
    core=no; crawl=no; old_word=""
    ! is_yes "${WRITFOLD_CORE:-}" || core=yes
    ! is_yes "${WRITFOLD_CRAWL:-}" || crawl=yes
    ! is_yes "${WRITFOLD_AGENT:-}" || old_word="WRITFOLD_AGENT"
    while [ $# -gt 0 ]; do
        case "$1" in
            --dry-run) dry_run=yes ;;
            --yes|-y) assume_yes=yes ;;
            --core) core=yes ;;
            --agent) old_word="--agent" ;;
            --crawl) crawl=yes ;;
            --plugin) plugin=yes ;;
            --no-plugin) plugin=no ;;
            --version)
                [ $# -ge 2 ] || bad_option "--version needs a value"
                version="$2"; shift ;;
            --version=*) version="${1#--version=}" ;;
            --prefix)
                [ $# -ge 2 ] || bad_option "--prefix needs a folder"
                install_dir="$2"; shift ;;
            --prefix=*) install_dir="${1#--prefix=}" ;;
            --help|-h) usage; exit 0 ;;
            *) bad_option "unknown option: $(clean "$1")" ;;
        esac
        shift
    done
    if [ "$core" = yes ] && [ -n "$old_word" ]; then
        refuse_early "$old_word asks for the agent and --core leaves it out" "run it again with one of the two"
    fi
    pinned=no
    if [ -z "$version" ]; then
        version="$WRITFOLD_DEFAULT_VERSION"
    else
        version="${version#v}"
    fi
    case "$version" in
        ""|*[!0-9A-Za-z.+-]*)
            refuse_early "not a version: '$(clean "$version")'" "give one like $WRITFOLD_DEFAULT_VERSION" ;;
    esac
    [ "$version" != "$WRITFOLD_DEFAULT_VERSION" ] || pinned=yes
    head_version="$version"
}

# ---- Checks that touch nothing -------------------------------------------

have() {
    command -v "$1" >/dev/null 2>&1
}

check_system() {
    os="$(uname -s)"
    arch="$(uname -m)"
    case "$os:$arch" in
        Linux:x86_64|Linux:amd64) ;;
        *)
            case "$os" in
                Darwin) found="macOS on $arch" then_do="run the same command in a Linux x86_64 machine or container" ;;
                MINGW*|MSYS*|CYGWIN*) found="native Windows" then_do="run the same command inside WSL2" ;;
                *) found="$os on $arch" then_do="run the same command in a Linux x86_64 machine or container" ;;
            esac
            refuse_early "this is $(clean "$found")" "$then_do" \
                "Writfold ships one build, for Linux on x86_64, which includes WSL2" ;;
    esac
    platform="Linux x86_64"
    if grep -qi microsoft /proc/sys/kernel/osrelease 2>/dev/null; then
        platform="Linux x86_64 (WSL)"
    fi
    if have curl; then
        DOWNLOADER=curl
    elif have wget; then
        DOWNLOADER=wget
    else
        refuse_early "neither curl nor wget is here to download with" "install curl, then run the same command again"
    fi
    if have sha256sum; then
        HASHER=sha256sum
    elif have shasum; then
        HASHER=shasum
    else
        refuse_early "neither sha256sum nor shasum is here, and nothing is installed unverified" \
            "install coreutils, then run the same command again"
    fi
}

# The folder must be one this user can write, and each file a file.
check_folder() {
    if [ -z "$install_dir" ]; then
        [ -n "${HOME:-}" ] || refuse_early "HOME is not set" "add -s -- --prefix DIR to the command"
        install_dir="$HOME/.local/bin"
    fi
    case "$install_dir" in
        /*) ;;
        *) install_dir="$(pwd)/$install_dir" ;;
    esac
    install_dir="${install_dir%/}"
    other="add -s -- --prefix DIR for a folder you own"
    [ -n "$install_dir" ] || refuse_early "/ is not a folder to install into" "$other"
    if [ -e "$install_dir" ] && [ ! -d "$install_dir" ]; then
        refuse_early "$(short "$install_dir") exists and is not a folder" "$other"
    fi
    nearest="$install_dir"
    while [ ! -e "$nearest" ] && [ -n "${nearest%/*}" ]; do
        nearest="${nearest%/*}"
    done
    if [ ! -d "$nearest" ] || [ ! -w "$nearest" ]; then
        refuse_early "$(short "$nearest") is not a folder $(id -un) can write" "$other" \
            "this installer never uses sudo"
    fi
}

# First line of `FILE --version`, or nothing if it does not run.
version_of() {
    "$1" --version </dev/null 2>/dev/null | sed -n '1p' || true
}

# The version number FILE reports, or nothing.
number_of() {
    number="$(version_of "$1" | awk 'NR == 1 { print $2 }')"
    case "$number" in
        *[!0-9A-Za-z.+-]*) number="" ;;
    esac
    printf '%s' "$number"
}

# Sets `files` (what this run installs), `mode` (fresh or update), and for an
# update what is there already and what is added.
choose_files() {
    check_folder
    mode=fresh; old_version=""
    if [ -f "$install_dir/writfold" ]; then
        mode=update
        old_version="$(number_of "$install_dir/writfold")"
    fi
    files="writfold"
    if [ "$core" = no ] || [ -e "$install_dir/writfold-agent" ]; then
        files="$files writfold-agent"
    fi
    if [ "$crawl" = yes ] || [ -e "$install_dir/writfold-crawl" ]; then
        files="$files writfold-crawl"
    fi
    total=0; there=""; added=""
    for name in $files; do
        total=$((total + 1))
        [ ! -d "$install_dir/$name" ] \
            || refuse_early "$(short "$install_dir/$name") is a folder" "add -s -- --prefix DIR for another folder"
        if [ -e "$install_dir/$name" ]; then
            there="$there${there:+ }$name"
        else
            added="$added${added:+ }$name"
        fi
    done
}

pin_of() {
    [ "$pinned" = yes ] || return 0
    case "$1" in
        writfold) printf '%s' "$WRITFOLD_DEFAULT_SHA256" ;;
        writfold-agent) printf '%s' "$WRITFOLD_DEFAULT_AGENT_SHA256" ;;
        writfold-crawl) printf '%s' "$WRITFOLD_DEFAULT_CRAWL_SHA256" ;;
    esac
}

# The stamped length of NAME in bytes; nothing for another version.
size_of() {
    [ "$pinned" = yes ] || return 0
    case "$1" in
        writfold) printf '%s' "$WRITFOLD_DEFAULT_SIZE" ;;
        writfold-agent) printf '%s' "$WRITFOLD_DEFAULT_AGENT_SIZE" ;;
        writfold-crawl) printf '%s' "$WRITFOLD_DEFAULT_CRAWL_SIZE" ;;
    esac
}

# BYTES in MiB, to one decimal.
mib() {
    LC_ALL=C awk -v bytes="$1" 'BEGIN { printf "%.1f MiB", bytes / 1048576 }' </dev/null
}

# Sets total_bytes: the lengths of this run's files together.
sum_sizes() {
    total_bytes=0
    for name in $files; do
        total_bytes=$((total_bytes + $(size_of "$name")))
    done
}

sha256_of() {
    if [ "$HASHER" = sha256sum ]; then
        sha256sum "$1"
    else
        shasum -a 256 "$1"
    fi 2>/dev/null | awk '{ print $1 }'
}

# True when every file of this run is there already, byte for byte the pinned
# one. No request is needed to know it.
up_to_date() {
    [ "$pinned" = yes ] || return 1
    for name in $files; do
        [ -f "$install_dir/$name" ] && [ -x "$install_dir/$name" ] || return 1
        [ "$(sha256_of "$install_dir/$name")" = "$(pin_of "$name")" ] || return 1
    done
}

# ---- The plan ------------------------------------------------------------

says_of() {
    case "$1" in
        writfold)
            if [ "$core" = yes ]; then
                printf '%s' "project memory (\`$(nb "writfold kb")\`) and the hooks for Claude Code"
            else
                printf '%s' "the command you type; \`$(nb "writfold kb")\` is the project memory"
            fi ;;
        writfold-agent) printf '%s' "the coding agent that \`writfold\` starts" ;;
        writfold-crawl) printf '%s' "the crawler: saves web pages as snapshots a KB can cite" ;;
    esac
}

# Each file, its size and what it is, in columns; a description that is long
# wraps in its column. Under 44 cells for that column, each goes under its
# name. Another version has no sizes.
plan_files() {
    column=0
    for name in $files; do
        [ "$pinned" = yes ] || break
        size="$(mib "$(size_of "$name")")"
        [ "${#size}" -le "$column" ] || column=${#size}
    done
    indent=19
    [ "$column" = 0 ] || indent=$((indent + column + 2))
    beside=yes
    [ $((width - indent)) -ge 44 ] || beside=no
    for name in $files; do
        pad="$(printf '%-17s' "$name")"
        says="$(says_of "$name")"
        size=""
        [ "$column" = 0 ] || size="$(printf "%${column}s" "$(mib "$(size_of "$name")")")"
        if [ "$beside" = yes ]; then
            row "  $pad${size:+$size  }" "  $C_BOLD$name$C_OFF${pad#"$name"}${size:+$size  }" "$indent" "$C_DIM" "$says"
        else
            printf '  %s\n' "$C_BOLD$name$C_OFF${size:+${pad#"$name"}$size}"
            more "$C_DIM" "$says"
        fi
    done
}

old_word_row() {
    [ -n "$old_word" ] || return 0
    sub "$C_DIM" "$old_word is no longer needed: the agent is part of every install. Going on as without it."
}

release_row() {
    from="${base#https://}"
    from="${from%/releases/download}"
    checked=""
    [ "$pinned" = yes ] \
        || checked=" $SEP checked against its own .sha256 files only (this installer carries the checksums of $WRITFOLD_DEFAULT_VERSION)"
    sub "$C_DIM" "v$version from $from$checked $SEP nothing is installed until every SHA-256 matches"
    case "$base" in
        "https://github.com/$REPO/releases/download") ;;
        https://*) sub "$C_WARN" "the download base was set by WRITFOLD_DOWNLOAD_BASE" ;;
        *) sub "$C_WARN" "the download base was set by WRITFOLD_DOWNLOAD_BASE, and it is not HTTPS" ;;
    esac
}

show_update_plan() {
    number=" $version"
    if [ -n "$old_version" ] && [ "$old_version" != "$version" ]; then
        number=" $old_version $ARROW $version"
    fi
    title=" $SEP update"
    [ "$dry_run" = no ] || title="$title $SEP dry run"
    head_row "Writfold" "$number" "$title"
    old_word_row
    # shellcheck disable=SC2086 # a list of this script's own names
    set -- $there
    if [ $# -eq 1 ]; then
        updates="updates $1"
    else
        updates="updates the $(count_word $#) Writfold files"
    fi
    adds="adds nothing"
    [ -z "$added" ] || adds="adds $added"
    [ "$plugin" != yes ] || adds="$adds and the Claude Code plugin"
    sub "$C_DIM" "$updates in $(short "$install_dir") $SEP $adds $SEP asks nothing"
    if [ "$pinned" = no ] || [ "$base" != "https://github.com/$REPO/releases/download" ]; then
        release_row
    fi
}

show_plan() {
    if [ "$mode" = update ]; then
        show_update_plan
        return 0
    fi
    title=" $SEP install"
    [ "$core" = no ] || title="$title $SEP Core alone"
    [ "$dry_run" = no ] || title="$title $SEP dry run"
    head_row "Writfold" " $version" "$title"
    old_word_row
    whom="for you alone, without sudo"
    [ "$(id -u)" != 0 ] || whom="for root alone"
    sub "$C_DIM" "into $(short "$install_dir"), $whom $SEP $platform"
    release_row
    if [ "$dry_run" = no ]; then
        claude_too=", Claude Code"
        [ "$plugin" != yes ] || claude_too=""
        sub "$C_DIM" "not touched: shell startup files$claude_too, any other path $SEP $(nb "--dry-run lists every path")"
    fi
    blank
    plan_files
    blank
}

# ---- --dry-run -----------------------------------------------------------

# listed LABEL TEXT: a row of the dry run's list.
listed() {
    pad="$(printf '%-9s' "$1")"
    row "  $pad" "  $C_DIM$pad$C_OFF" 11 "" "$2"
}

# What a run on a terminal would offer after the install.
offered_in_dry_run() {
    [ "$offer_plugin$offer_crawl" != nono ] || return 0
    case "$left_why" in
        ""|"there is no terminal") ;;
        *) return 0 ;;
    esac
    listed offers "on a terminal, after the install, each only if you tick it:"
    if [ "$offer_plugin" = yes ]; then
        listed "" "Claude Code plugin:"
        listed "" "$MARKETPLACE_CMD"
        listed "" "$PLUGIN_CMD"
        listed "" "claude writes under $(short "$claude_dir")"
    fi
    if [ "$offer_crawl" = yes ]; then
        listed "" "the crawler:"
        listed "" "writfold-crawl-$PLATFORM_SUFFIX"
        listed "" "and its .sha256"
        listed "" "$(short "$install_dir/writfold-crawl")$(size_after writfold-crawl)"
    fi
}

show_dry_run() {
    [ "$mode" = fresh ] || blank
    listed fetches "$base/v$version/"
    for name in $files; do
        listed "" "$name-$PLATFORM_SUFFIX and its .sha256"
    done
    tmp_root="${TMPDIR:-/tmp}"
    listed into "$(short "${tmp_root%/}")/writfold-install.XXXXXX/, a new folder, removed when the installer exits"
    label=expects
    for name in $files; do
        if [ "$pinned" = yes ] && [ $((11 + 16 + 64)) -le "$width" ]; then
            listed "$label" "$(printf '%-16s' "$name")$(pin_of "$name")"
        elif [ "$pinned" = yes ]; then
            listed "$label" "$name"
            listed "" "$(pin_of "$name")"
        else
            listed "$label" "$(printf '%-16s' "$name")what its .sha256 file says"
        fi
        label=""
    done
    [ -d "$install_dir" ] || listed creates "$(short "$install_dir")"
    case "$total" in
        1) times=""; matched="it has" ;;
        2) times=", twice"; matched="both have" ;;
        *) times=", three times"; matched="all three have" ;;
    esac
    listed writes "$(short "$install_dir")/.writfold-install.XXXXXX$times; renamed when $matched matched to"
    for name in $files; do
        is="new"
        [ ! -e "$install_dir/$name" ] || is="replaces $(number_of "$install_dir/$name")"
        listed "" "$(short "$install_dir/$name")  $is $SEP mode 755"
    done
    if [ "$plugin_plan" = run ]; then
        listed runs "$MARKETPLACE_CMD"
        listed "" "$PLUGIN_CMD"
        listed "" "claude writes under $(short "$claude_dir")"
    fi
    offered_in_dry_run
    row "  " "  " 2 "$C_DIM" "nothing else is read or written"
    sub "$C_GOOD" "dry run $SEP nothing was downloaded and nothing was written"
}

# ---- Room for the files --------------------------------------------------

# "DISK FREE_KIB" for the file system FOLDER is on, or will be made on;
# nothing when df cannot say.
disk_of() {
    at="$1"
    while [ ! -e "$at" ] && [ -n "${at%/*}" ]; do
        at="${at%/*}"
    done
    LC_ALL=C df -Pk "$at" 2>/dev/null | awk 'NR == 2 && $4 ~ /^[0-9]+$/ { print $1 ":" $2, $4 }'
}

# room_for DISK NEEDED_KIB FOLDER NEXT: or refuse.
room_for() {
    [ -n "$1" ] || return 0
    [ "${1##* }" -lt "$2" ] || return 0
    left="nothing was downloaded and nothing was written"
    [ "$placed" = no ] || left="$(as_it_was)"
    refuse "not enough space in $(short "$3")" "$4" \
        "needed $(mib $(($2 * 1024))), free $(mib $((${1##* } * 1024)))" "$left"
}

# The downloads and the files written from them are there at once, so one
# file system for both needs room for them twice.
check_space() {
    [ "$pinned" = yes ] || return 0
    sum_sizes
    tmp_root="${TMPDIR:-/tmp}"
    needed=$(((total_bytes + 1023) / 1024))
    tmp_disk="$(disk_of "$tmp_root")"
    dir_disk="$(disk_of "$install_dir")"
    tmp_needed=$needed
    if [ -n "$tmp_disk" ] && [ "${tmp_disk% *}" = "${dir_disk% *}" ]; then
        tmp_needed=$((needed * 2))
    fi
    room_for "$tmp_disk" "$tmp_needed" "${tmp_root%/}" \
        "set TMPDIR to a folder with room, then run the same command again"
    room_for "$dir_disk" "$needed" "$install_dir" \
        "free some space there, or add -s -- --prefix DIR for another disk"
}

# ---- Download and check --------------------------------------------------

fetch() {
    case "$DOWNLOADER" in
        curl)
            case "$1" in
                https://*)
                    curl --proto '=https' --proto-redir '=https' --tlsv1.2 \
                        -fsSL -o "$2" "$1" ;;
                *)
                    curl -fsSL -o "$2" "$1" ;;
            esac ;;
        wget)
            wget -nv -O "$2" "$1" ;;
    esac 2>"$TMP_DIR/err"
}

# download NAME URL FILE: or refuse, saying which way it failed.
download() {
    code=0
    fetch "$2" "$3" || code=$?
    [ "$code" != 0 ] || return 0
    reason="$(clean "$(sed -n '/./p' "$TMP_DIR/err" 2>/dev/null | tail -n 1)")"
    reason="$(printf '%s' "$reason" | sed 's/^curl: ([0-9]*) /curl: /')"
    [ -n "$reason" ] || reason="$DOWNLOADER exited with $code"
    file_row "$C_BAD" "$1" "$C_BAD" "not downloaded"
    case "$DOWNLOADER:$code:$reason" in
        curl:23:*|wget:3:*|*"No space left"*)
            refuse "a download could not be written ($reason)" \
                "free some space in ${TMPDIR:-/tmp}, or set TMPDIR, then run the same command again" \
                "$(as_it_was)" ;;
        *"error: 404"*|*"ERROR 404"*|*" 404 "*)
            if [ "$1" = writfold ]; then
                refuse "there is no release v$version" \
                    "see the versions at github.com/$REPO/releases" "$2" "$(as_it_was)"
            fi
            without="run it again with $(nb "-s -- --core --version $version") for Core alone"
            [ "$1" = writfold-agent ] || without="run it again without --crawl"
            [ "$placed" = no ] || without="run the same command again later, and leave the crawler unticked"
            refuse "release v$version has no $1" "$without" "$2" "$(as_it_was)" ;;
    esac
    refuse "the download failed ($reason)" "check the network, then run the same command again" \
        "$2" "$(as_it_was)"
}

# check_length NAME: the download is as long as the file this installer
# carries; a cut one is refused before it is hashed.
check_length() {
    wanted="$(size_of "$1")"
    [ -n "$wanted" ] || return 0
    got="$(wc -c <"$TMP_DIR/$1" | tr -d ' ')"
    [ "$got" != "$wanted" ] || return 0
    file_row "$C_BAD" "$1" "$C_BAD" "wrong length"
    refuse "$1 is not as long as release v$version's" "run it again; if it fails again, report it at $(nb "github.com/$REPO/issues")" \
        "expected $wanted bytes, received $got" \
        "$(keep_out)"
}

# check_file NAME: the download against its release .sha256 file and, for the
# pinned version, the checksum in this script.
check_file() {
    asset="$TMP_DIR/$1"
    expected="$(awk 'NR == 1 { print $1 }' "$asset.sha256" | tr 'A-F' 'a-f')"
    case "$expected" in
        *[!0-9a-f]*) expected="" ;;
    esac
    actual="$(sha256_of "$asset")"
    pin="$(pin_of "$1")"
    report="run it again; if it fails again, report it at $(nb "github.com/$REPO/issues")"
    if [ "${#expected}" != 64 ]; then
        file_row "$C_BAD" "$1" "$C_BAD" "does not match"
        refuse "the .sha256 file of $1 does not start with a SHA-256" "$report" "$(as_it_was)"
    fi
    wanted="${pin:-$expected}"
    if [ "$actual" != "$wanted" ] || [ "$actual" != "$expected" ]; then
        file_row "$C_BAD" "$1" "$C_BAD" "does not match"
        carries="expected is what this installer carries for v$version"
        if [ -z "$pin" ]; then
            why="expected is what the release's .sha256 file says"
        elif [ "$pin" = "$expected" ]; then
            why="$carries, and what the release's .sha256 file says"
        elif [ "$actual" = "$expected" ]; then
            why="$carries; the release's .sha256 file says what was received"
        elif [ "$actual" = "$pin" ]; then
            wanted="$expected"
            why="expected is what the release's .sha256 file says; this installer carries what was received"
        else
            why="$carries; the release's .sha256 file says $expected"
        fi
        refuse "$1 is not the file release v$version describes" "$report" \
            "expected  $wanted" "received  $actual" "$why" "$(keep_out)"
    fi
    printf '%s\n' "$actual" >"$asset.ok"
    file_row "$C_GOOD" "$1" "$C_DIM" "verified $SEP sha256 $(ends "$actual")"
}

fetch_files() {
    [ "$stage" = extra ] || stage=install
    make_tmp
    for name in $files; do
        url="$base/v$version/$name-$PLATFORM_SUFFIX"
        arriving_row "$name" downloading
        download "$name" "$url.sha256" "$TMP_DIR/$name.sha256"
        download "$name" "$url" "$TMP_DIR/$name"
        check_length "$name"
        check_file "$name"
    done
}

# ---- Stage and place -----------------------------------------------------

cannot_write() {
    refuse "could not write in $(short "$install_dir") (is the disk full?)" \
        "free some space there, then run the same command again" "$(as_it_was)"
}

make_folder() {
    [ ! -d "$install_dir" ] || return 0
    missing="$install_dir"
    while [ -n "$missing" ] && [ ! -d "$missing" ]; do
        printf '%s\n' "$missing" >>"$TMP_DIR/made"
        missing="${missing%/*}"
    done
    mkdir -p "$install_dir" 2>/dev/null || cannot_write
}

# stage_file NAME: write the verified download beside its place and run it.
# Leaves the path in $TMP_DIR/NAME.staged, unless the file there is already
# the same.
stage_file() {
    sha="$(cat "$TMP_DIR/$1.ok")"
    dest="$install_dir/$1"
    if [ -f "$dest" ] && [ -x "$dest" ] && [ "$(sha256_of "$dest")" = "$sha" ]; then
        return 0
    fi
    staged="$(mktemp "$install_dir/.writfold-install.XXXXXX" 2>/dev/null)" || cannot_write
    printf '%s\n' "$staged" >>"$TMP_DIR/staged"
    cat "$TMP_DIR/$1" 2>/dev/null >"$staged" || cannot_write
    chmod 755 "$staged" 2>/dev/null || cannot_write
    [ "$(sha256_of "$staged")" = "$sha" ] || cannot_write
    ran="$(version_of "$staged")"
    [ -n "$ran" ] || refuse "$1 does not run here" \
        "report it at $(nb "github.com/$REPO/issues"), with your distribution's name" \
        "its checksum matched, and \`$1 --version\` still failed" "$(as_it_was)"
    printf '%s\n' "$staged" >"$TMP_DIR/$1.staged"
}

stage_files() {
    make_folder
    for name in $files; do
        stage_file "$name"
    done
}

# The renames. A signal is noted and acted on after the last one, so the
# files there are never of two releases.
place_files() {
    held=""
    trap 'held=130' INT
    trap 'held=143' HUP TERM
    renamed=0
    for name in $files; do
        [ -f "$TMP_DIR/$name.staged" ] || continue
        staged="$(cat "$TMP_DIR/$name.staged")"
        if ! (trap '' INT HUP TERM; exec mv -f "$staged" "$install_dir/$name"); then
            left="$(as_it_was)"
            [ "$renamed" = 0 ] || left="$renamed of the files were replaced before this one; running it again finishes"
            refuse "could not rename into $(short "$install_dir/$name")" \
                "look at that path, then run the same command again" "$left"
        fi
        renamed=$((renamed + 1))
    done
    placed=yes
    stage=installed
    trap 'on_signal 130' INT
    trap 'on_signal 143' HUP TERM
    receipt
    [ -z "$held" ] || on_signal "$held"
}

receipt() {
    where="$(short "$install_dir")"
    if [ "$mode" = update ]; then
        change="$version"
        if [ -n "$old_version" ] && [ "$old_version" != "$version" ]; then
            change="$old_version $ARROW $version"
        fi
        sub "$C_GOOD" "updated $SEP $(files_word "$total") $SEP $change"
    else
        case "$total" in
            1) runs="it runs" ;;
            2) runs="both run" ;;
            *) runs="all run" ;;
        esac
        size=""
        if [ "$pinned" = yes ]; then
            sum_sizes
            size=" $SEP $(mib "$total_bytes")"
        fi
        by=""
        [ "$stage" != installed ] || [ "${ticked_crawl:-no}" = no ] || by=" $SEP ticked by you"
        sub "$C_GOOD" "installed $SEP $(files_word "$total")$size $SEP $runs from $where$by"
    fi
    for name in $files; do
        said="$(clean "$(version_of "$install_dir/$name")")"
        case "$said" in
            *"$version"*) ;;
            *) sub "$C_WARN" "asked for $version, but $name --version says '$said'" ;;
        esac
    done
}

# ---- The optional step ---------------------------------------------------

# Sets plugin_plan (run or no), what the list would offer (offer_plugin,
# offer_crawl) and left_why (why there is no list). An update offers nothing.
plan_optional() {
    if [ -n "${CLAUDE_CONFIG_DIR:-}" ]; then
        claude_dir="$CLAUDE_CONFIG_DIR"
    else
        claude_dir="${HOME:-}/.claude"
    fi
    claude_here=no
    ! have claude || claude_here=yes
    plugin_plan=no; offer_plugin=no; offer_crawl=no; left_why=""
    [ "$plugin" != yes ] || plugin_plan=run
    [ "$mode" = fresh ] || return 0
    [ "$plugin" != ask ] || [ "$claude_here" = no ] || offer_plugin=yes
    [ "$crawl" = yes ] || [ -e "$install_dir/writfold-crawl" ] || offer_crawl=yes
    if [ "$assume_yes" = yes ]; then
        left_why="--yes was given"
    elif [ "$core" = yes ]; then
        left_why="Core alone"
    elif [ "${TERM:-}" = dumb ]; then
        left_why="TERM is dumb"
    elif [ "$out_tty" != yes ] || ! (: </dev/tty) 2>/dev/null; then
        left_why="there is no terminal"
    fi
}

# The list is drawn by the agent that was just checked and installed. Every
# word of every row is here; the answer is the ticked ids, one a line, and
# this script does the rest. The agent reads the keys from the terminal.
ask_list() {
    set -- --title Optional --lead "Writfold is installed. Add anything else?" \
        --note "None of these is needed to start."
    if [ "$offer_plugin" = yes ]; then
        set -- "$@" --row plugin "Claude Code plugin" \
            "hooks and skills, so Claude Code works under a project's rules" \
            --does plugin runs "\$ $MARKETPLACE_CMD" \
            --does plugin "" "\$ $PLUGIN_CMD" \
            --does plugin writes "Claude Code's own records under $(short "$claude_dir"); this installer writes nothing there"
    fi
    if [ "$offer_crawl" = yes ]; then
        set -- "$@" --row crawl "The crawler" \
            "fetches web pages into a snapshot store a KB can cite" \
            --does crawl fetches "$base/v$version/writfold-crawl-$PLATFORM_SUFFIX and its .sha256" \
            --does crawl writes "$(short "$install_dir/writfold-crawl")$(size_after writfold-crawl)"
    fi
    make_tmp
    code=0
    "$install_dir/writfold-agent" choose "$@" </dev/null >"$TMP_DIR/picked" 2>"$TMP_DIR/choose" || code=$?
}

# size_after NAME: " · 2.9 MiB", or nothing when the size is not known.
size_after() {
    bytes="$(size_of "$1")"
    [ -z "$bytes" ] || printf ' %s %s' "$SEP" "$(mib "$bytes")"
}

# The crawler, by the same steps as the files before it.
add_crawler() {
    kept="$files"
    files="writfold-crawl"; total=1; stage=extra
    check_space
    fetch_files
    stage_files
    place_files
    files="$kept writfold-crawl"
}

# plugin_head COLOUR: the block's head and the two commands it is about.
plugin_head() {
    file_row "$1" "Claude Code plugin" "" ""
    sub "$C_DIM" "$(nb "$MARKETPLACE_CMD")"
    sub "$C_DIM" "$(nb "$PLUGIN_CMD")"
}

# run_plugin WHY
run_plugin() {
    if [ "$claude_here" = no ]; then
        plugin_head "$C_BAD"
        sub "$C_BAD" "$G_NO not added: the claude command is not on PATH"
        more "" "Writfold is installed. With Claude Code there, run the two commands above."
        status=1
        return 0
    fi
    make_tmp
    stage=plugin
    arriving_row "Claude Code plugin" " running claude"
    # Both arguments are fixed strings; nothing downloaded is passed on. The
    # first command may fail when the marketplace was added before.
    claude plugin marketplace add writfold-dev/writfold </dev/null >"$TMP_DIR/claude" 2>&1 || true
    if claude plugin install writfold@writfold </dev/null >>"$TMP_DIR/claude" 2>&1; then
        plugin_head "$C_GOOD"
        sub "$C_GOOD" "added $SEP Claude Code wrote under $(short "$claude_dir") $SEP $1"
        plugin_added=yes
    else
        plugin_head "$C_BAD"
        sub "$C_BAD" "$G_NO not added: \`claude plugin install\` failed"
        tail -n 4 "$TMP_DIR/claude" | tr -d '\000-\010\013-\037\177' >"$TMP_DIR/said"
        while IFS= read -r said; do
            more "$C_DIM" "$said"
        done <"$TMP_DIR/said"
        more "" "Writfold is installed. To see the error, run the two commands yourself."
        status=1
    fi
    stage=installed
}

# not_asked_row WHY: what was not offered, and the flag for each.
not_asked_row() {
    list=""
    [ "$offer_plugin" != yes ] || list="$(nb "the Claude Code plugin (--plugin)")"
    [ "$offer_crawl" != yes ] || list="$list${list:+ $SEP }$(nb "the crawler (--crawl)")"
    sub "$C_DIM" "not asked, $1: $list"
}

nothing_added_row() {
    case "$offer_plugin$offer_crawl" in
        yesyes) flags="$(nb "-s -- --plugin"), or --crawl" ;;
        yesno) flags="$(nb "-s -- --plugin")" ;;
        *) flags="$(nb "-s -- --crawl")" ;;
    esac
    sub "$C_DIM" "nothing optional was added $SEP later: the same command with $flags"
}

# Do what was ticked, in the rows' order. An id that was not offered does
# nothing.
list_step() {
    ask_list
    case "$code" in
        0) ;;
        130)
            # The list took Ctrl+C as a key and removed its rows.
            sub "$C_AMBER" "stopped by you $SEP Writfold is installed $SEP nothing optional was added"
            exit 130 ;;
        *)
            not_asked_row "the list could not be drawn"
            return 0 ;;
    esac
    ticked_plugin=no; ticked_crawl=no
    while IFS= read -r answer; do
        case "$answer:$offer_plugin:$offer_crawl" in
            plugin:yes:*) ticked_plugin=yes ;;
            crawl:*:yes) ticked_crawl=yes ;;
            *) sub "$C_WARN" "the list answered '$(clean "$answer")', which was not offered; ignored" ;;
        esac
    done <"$TMP_DIR/picked"
    [ "$ticked_plugin$ticked_crawl" != nono ] || nothing_added_row
    [ "$ticked_plugin" = no ] || run_plugin "ticked by you"
    [ "$ticked_crawl" = no ] || add_crawler
}

optional_step() {
    plugin_added=no
    [ "$plugin_plan" != run ] || run_plugin "asked for with --plugin"
    [ "$offer_plugin$offer_crawl" != nono ] || return 0
    if [ -n "$left_why" ]; then
        not_asked_row "$left_why"
    else
        list_step
    fi
}

# ---- The last rows -------------------------------------------------------

on_path() {
    case ":${PATH:-}:" in
        *":$install_dir:"*) return 0 ;;
    esac
    return 1
}

# The line that puts the folder on PATH, for the login shell.
path_line() {
    shown="$install_dir"
    case "$install_dir" in
        "${HOME:-/nonexistent}"/*) shown="\$HOME/$(printf '%s' "${install_dir#"$HOME"/}" | sed 's/[\\"$`]/\\&/g')" ;;
        *) shown="$(printf '%s' "$install_dir" | sed 's/[\\"$`]/\\&/g')" ;;
    esac
    case "${SHELL:-}" in
        */fish) nb "fish_add_path \"$shown\"" ;;
        *) nb "export PATH=\"$shown:\$PATH\"" ;;
    esac
}

path_warning() {
    if on_path; then
        found_first="$(command -v writfold 2>/dev/null || true)"
        if [ -n "$found_first" ] && [ "$found_first" != "$install_dir/writfold" ]; then
            sub "$C_WARN" "another writfold comes first on your PATH: $(short "$found_first")"
        fi
    else
        sub "$C_WARN" "$(short "$install_dir") is not on your PATH, and no startup file was edited"
    fi
}

# After an update or a run that found nothing to do.
show_path_only() {
    path_warning
    on_path || next_row "$(path_line)"
}

show_done() {
    if [ "$mode" = update ]; then
        show_path_only
        return 0
    fi
    name="Writfold"
    [ "$core" = no ] || name="Writfold Core"
    blank
    head_row "$name" " $version is installed" ""
    list=""
    for file in $files; do
        list="$list${list:+ $SEP }$(short "$install_dir/$file")"
    done
    [ "$plugin_added" = no ] || list="$list $SEP the Claude Code plugin"
    sub "$C_DIM" "$list"
    step="go to a project and type writfold, then /login"
    if [ "$core" = yes ]; then
        sub "$C_DIM" "without the coding agent: \`writfold\` alone prints its help $SEP leave out --core to add it"
        step="in a Git repository, type $(nb "writfold kb init")"
    fi
    path_warning
    on_path || step="$(path_line)   then $step"
    next_row "$step"
}

show_current() {
    title=""
    [ "$dry_run" = no ] || title=" $SEP dry run"
    head_row "Writfold" " $version is already installed" "$title"
    old_word_row
    if [ "$total" = 1 ]; then
        are="writfold in $(short "$install_dir") is"
    else
        are="the $(count_word "$total") files in $(short "$install_dir") are"
    fi
    sub "$C_GOOD" "current $SEP $are this release's, by SHA-256 $SEP nothing was downloaded"
}

main() {
    TMP_DIR=""; stage=start; headed=no; placed=no; status=0; line_open=no; out_tty=no; live_cells=0; head_version=""
    trap cleanup EXIT
    trap 'on_signal 130' INT
    trap 'on_signal 143' HUP TERM
    setup_screen
    read_flags "$@"
    check_system
    choose_files
    plan_optional
    if up_to_date; then
        mode=update
        show_current
        if [ "$dry_run" = yes ]; then
            [ "$plugin_plan" != run ] || listed runs "$MARKETPLACE_CMD; $PLUGIN_CMD"
        else
            placed=yes
            stage=installed
            [ "$plugin_plan" != run ] || run_plugin "asked for with --plugin"
            show_path_only
        fi
        exit "$status"
    fi
    show_plan
    if [ "$dry_run" = yes ]; then
        show_dry_run
        exit 0
    fi
    check_space
    fetch_files
    stage_files
    place_files
    optional_step
    show_done
    exit "$status"
}

{ main "$@"; }
