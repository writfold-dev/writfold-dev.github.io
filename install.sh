#!/bin/sh
# Writfold installer.
#
#   curl -fsSL https://writfold.dev/install.sh | sh
#   curl -fsSL https://writfold.dev/install.sh | sh -s -- --dry-run
#   curl -fsSL https://writfold.dev/install.sh | sh -s -- --core
#   curl -fsSL https://writfold.dev/install.sh | sh -s -- --uninstall
#   curl -fsSL https://writfold.dev/install.sh | sh -s -- --help
#
# It installs `writfold`, the command you type, and `writfold-agent`, the
# coding agent it starts (with --core, `writfold` alone), into ~/.local/bin.
# What main() does, in order:
#   1. setup_screen   how to print: colour, glyphs, width (reads only)
#   2. read_flags     the options and the environment
#   3. check_system   Linux x86_64, a downloader, a SHA-256 tool
#   4. choose_files   the folder, root/sudo check, and which files this run installs
#   5. check_space    free space in temporary and install folders before requests
#   6. show_plan      what will be installed, before the first request
#   7. fetch_files    download into a new temporary folder; length and SHA-256
#                     of each file must match before anything is installed
#   8. stage_files    write each beside its place and run it with --version
#   9. place_files    rename them into place (signals are held meanwhile)
#  10. optional_step  the optional list (plugin, crawler, PATH), only on a
#                     terminal after a fresh install, drawn by writfold-agent
#  11. show_done      where it is, and the one next step
#
# It never uses sudo, never edits shell startup files unless you tick the
# PATH row that shows the exact line and file, reads no key and sets no
# terminal mode, and writes nothing under Claude Code's folder itself: the
# plugin step runs `claude`, only if you tick it or pass --plugin.
# --dry-run lists every address and path without touching any of them.
#
# Everything runs from main(), called on the last line, so a download that
# is cut short defines functions and then stops without running anything.

set -eu

# The release installed by default. The website's release step rewrites
# these seven lines together (see the release notes for the site).
WRITFOLD_DEFAULT_VERSION="0.7.0-dev.14"
WRITFOLD_DEFAULT_SHA256="32b728872b3f4066ff683b551dc09c4bf917123767632d82de7989d61fe7648b"
WRITFOLD_DEFAULT_AGENT_SHA256="38085d214f17c1e67fdf98ed0a5fa76c1192e12745b1544398ba0827f664ed6a"
WRITFOLD_DEFAULT_CRAWL_SHA256="a69dcd3a2d8c4576efaaf9fbf7bfcd4dcb6869ef829cb69ebb8e85b72821320d"
WRITFOLD_DEFAULT_SIZE="18633072"
WRITFOLD_DEFAULT_AGENT_SIZE="36498448"
WRITFOLD_DEFAULT_CRAWL_SIZE="3883792"

REPO="writfold-dev/writfold"
PLATFORM_SUFFIX="x86_64-linux-musl"
MARKETPLACE_CMD="claude plugin marketplace add writfold-dev/writfold"
PLUGIN_CMD="claude plugin install writfold@writfold"
PLUGIN_UNINSTALL_CMD="claude plugin uninstall writfold@writfold"
PATH_MARKER="# added by the Writfold installer"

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
    G_LIT="▪" G_EMPTY="▫"
    locale_name="${LC_ALL:-${LC_CTYPE:-${LANG:-}}}"
    case "$locale_name" in
        ""|*[Uu][Tt][Ff]8*|*[Uu][Tt][Ff]-8*) plain_glyphs=no ;;
        *) plain_glyphs=yes ;;
    esac
    [ "${WRITFOLD_ASCII:-}" != 1 ] || plain_glyphs=yes
    if [ "$plain_glyphs" = yes ]; then
        G_HEAD="+" G_FILE="*" G_SUB="|" G_NO="x" SEP="-" ELL="~" ARROW="->"
        G_LIT="#" G_EMPTY="."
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
    poll_delay=""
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
    end_live
    if [ -z "$4" ]; then
        row "$G_FILE $2" "$1$G_FILE$C_OFF $C_BOLD$2$C_OFF" 4 "" ""
        return 0
    fi
    pad="$(printf '%-17s' "$2")"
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

# Byte count of FILE.
file_bytes() {
    fb_n="$(wc -c <"$1" 2>/dev/null | tr -d ' ')" || fb_n=0
    case "$fb_n" in
        ""|*[!0-9]*) fb_n=0 ;;
    esac
    printf '%s' "$fb_n"
}

# Bytes formatted as MiB to one decimal, without the unit (e.g. "11.3").
mib_num() {
    mn_t=$(( ($1 * 10 + 524288) / 1048576 ))
    printf '%d.%d' $((mn_t / 10)) $((mn_t % 10))
}

# Bytes formatted as MiB to one decimal, with the unit (e.g. "11.3 MiB").
mib_of() {
    printf '%s MiB' "$(mib_num "$1")"
}

# Filled cells of an 8-cell meter: 0 only at 0, 8 only at >= total.
meter_lit() {
    if [ "$1" -le 0 ]; then
        printf '0'
    elif [ "$1" -ge "$2" ]; then
        printf '8'
    else
        ml_r=$(( ($1 * 8 + $2 / 2) / $2 ))
        [ "$ml_r" -ge 1 ] || ml_r=1
        [ "$ml_r" -le 7 ] || ml_r=7
        printf '%d' "$ml_r"
    fi
}

# draw_progress NAME FILE TOTAL PAD: rewrite the arriving file's row in place
# using \r only (never cursor-up, never ESC when NO_COLOR is set).
draw_progress() {
    dp_name="$1"; dp_file="$2"; dp_total="$3"; dp_pad="$4"
    if [ -f "$dp_file" ]; then
        dp_got="$(file_bytes "$dp_file")"
    else
        dp_got=0
    fi
    dp_lit="$(meter_lit "$dp_got" "$dp_total")"
    dp_on=""; dp_off=""; dp_i=0
    while [ "$dp_i" -lt 8 ]; do
        if [ "$dp_i" -lt "$dp_lit" ]; then
            dp_on="$dp_on$G_LIT"
        else
            dp_off="$dp_off$G_EMPTY"
        fi
        dp_i=$((dp_i + 1))
    done
    dp_text="$(mib_num "$dp_got") of $(mib_of "$dp_total")"
    dp_len=$((2 + ${#dp_pad} + 8 + 1 + ${#dp_text}))
    dp_tail=""
    if [ "$dp_len" -lt "$live_cells" ]; then
        dp_tail="$(printf "%$((live_cells - dp_len))s" "")"
    fi
    printf '\r%s %s%s%s%s %s%s' \
        "$C_AMBER$G_FILE$C_OFF" "$C_BOLD$dp_name$C_OFF" "${dp_pad#"$dp_name"}" \
        "$C_AMBER$dp_on$C_OFF" "$C_FAINT$dp_off$C_OFF" \
        "$C_DIM$dp_text$C_OFF" "$dp_tail"
}

probe_sleep() {
    [ -z "$poll_delay" ] || return 0
    if sleep 0.01 2>/dev/null; then
        poll_delay="0.2"
    else
        poll_delay="1"
    fi
}

# Background progress watcher: polls the file size on disk and rewrites the
# last row in place. Kills its sleep child on TERM/INT/HUP so no child lingers.
watch_progress() {
    wp_name="$1"; wp_file="$2"; wp_total="$3"; wp_pad="$4"
    wp_sleep=""
    trap '[ -z "$wp_sleep" ] || kill "$wp_sleep" 2>/dev/null || true; exit 0' TERM INT HUP
    while :; do
        draw_progress "$wp_name" "$wp_file" "$wp_total" "$wp_pad"
        sleep "$poll_delay" &
        wp_sleep=$!
        wait "$wp_sleep" 2>/dev/null || true
        wp_sleep=""
    done
}

start_watcher() {
    [ "$live" = yes ] || return 0
    sw_name="$1"; sw_file="$2"; sw_total="$3"
    if [ -z "$sw_total" ] || [ "$sw_total" -le 0 ] 2>/dev/null; then
        arriving_row "$sw_name" downloading
        return 0
    fi
    probe_sleep
    sw_pad="$(printf '%-17s' "$sw_name")"
    sw_tot_s="$(mib_of "$sw_total")"
    # Reserve enough cells for "<total> of <total> MiB" plus a small margin,
    # capped below terminal width so \r never wraps to a second line.
    live_cells=$((2 + ${#sw_pad} + 8 + 1 + ${#sw_tot_s} + 4 + ${#sw_tot_s} + 2))
    if [ "$width" -gt 1 ] && [ "$live_cells" -ge "$width" ]; then
        live_cells=$((width - 1))
    fi
    line_open=yes
    watch_progress "$sw_name" "$sw_file" "$sw_total" "$sw_pad" &
    watch_pid=$!
}

stop_watcher() {
    [ -n "${watch_pid:-}" ] || return 0
    kill "$watch_pid" 2>/dev/null || true
    wait "$watch_pid" 2>/dev/null || true
    watch_pid=""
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
    stop_watcher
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
            fr_val="${1#*  }"
            # A checksum is never cut: a narrow terminal has it on its own row.
            if [ $((14 + ${#fr_val})) -le "$width" ]; then
                row "    ${1%%  *}  " "    $C_DIM${1%%  *}$C_OFF  " 4 "" "$fr_val"
            else
                more "$C_DIM" "${1%%  *}"
                more "" "$fr_val"
            fi ;;
        "expected is "*|http*|"nothing was downloaded"*) more "$C_DIM" "$1" ;;
        *) more "" "$1" ;;
    esac
}

# Refused before anything was requested or written.
refuse_early() {
    refuse "$1" "$2" "${3:-}" "nothing was downloaded and nothing was written"
}

as_it_was() {
    if [ "${optional_crawl:-no}" = yes ]; then
        printf 'writfold-crawl was not installed; Writfold stays installed in %s' "$(short "$install_dir")"
    else
        printf 'nothing was installed: %s is as it was' "$(short "$install_dir")"
    fi
}

on_signal() {
    trap '' INT HUP TERM
    stop_watcher
    [ "$line_open" != yes ] && [ "$out_tty" != yes ] || blank
    line_open=no
    who="stopped by you"
    [ "$1" = 130 ] || who="stopped"
    case "$stage" in
        start) sub "$C_AMBER" "$who $SEP nothing was installed $SEP nothing was written" ;;
        install) sub "$C_AMBER" "$who $SEP nothing was installed $SEP the downloads are deleted $SEP $(short "$install_dir") is as it was" ;;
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
    stop_watcher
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
  --plugin         Also the Claude Code plugin, without asking.
  --no-plugin      Never run the plugin step and never ask about it.
  --yes            Ask nothing.
  --version V      Release V instead of $WRITFOLD_DEFAULT_VERSION.
  --prefix DIR     Put the files in DIR. Default: \$HOME/.local/bin
  --uninstall      Remove the Writfold files in the install folder and
                   name what is kept.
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

After a fresh install on a terminal, an unticked list offers the Claude Code
plugin (writing under \$CLAUDE_CONFIG_DIR or ~/.claude), the crawler, and a
PATH line. Nothing optional is added unless you tick it or pass its flag.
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
    prefix_given=no
    [ -z "$install_dir" ] || prefix_given=yes
    base="${WRITFOLD_DOWNLOAD_BASE:-https://github.com/$REPO/releases/download}"
    plugin=ask; assume_yes=no; dry_run=no; uninstall=no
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
            --uninstall) uninstall=yes ;;
            --version)
                [ $# -ge 2 ] || bad_option "--version needs a value"
                version="$2"; shift ;;
            --version=*) version="${1#--version=}" ;;
            --prefix)
                [ $# -ge 2 ] || bad_option "--prefix needs a folder"
                install_dir="$2"; prefix_given=yes; shift ;;
            --prefix=*) install_dir="${1#--prefix=}"; prefix_given=yes ;;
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

owner_uid_of() {
    if have stat; then
        stat -c %u "$1" 2>/dev/null || true
    else
        ls -ldn "$1" 2>/dev/null | awk '{ print $3 }' || true
    fi
}

owner_name_of() {
    if have stat; then
        stat -c %U "$1" 2>/dev/null || true
    else
        ls -ld "$1" 2>/dev/null | awk '{ print $3 }' || true
    fi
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

resolve_install_dir() {
    if [ -z "$install_dir" ]; then
        [ -n "${HOME:-}" ] || refuse_early "HOME is not set" "add -s -- --prefix DIR to the command"
        install_dir="$HOME/.local/bin"
    fi
    case "$install_dir" in
        /*) ;;
        *) install_dir="$(pwd)/$install_dir" ;;
    esac
    install_dir="${install_dir%/}"
    [ -n "$install_dir" ] || refuse_early "/ is not a folder to install into" "add -s -- --prefix DIR for a folder you own"
}

# Refuse running as root inside another user's home folder (sudo preserving
# HOME). Root in root's own home, or with --prefix in a root-owned folder,
# proceeds and says so in the opening row.
check_root() {
    run_uid="$(id -u)"
    is_root=no
    [ "$run_uid" = 0 ] || return 0
    is_root=yes
    if [ "$prefix_given" = no ]; then
        home_uid="$(owner_uid_of "$HOME")"
        if [ -n "$home_uid" ] && [ "$home_uid" != 0 ]; then
            home_owner="$(owner_name_of "$HOME")"
            [ -n "$home_owner" ] && [ "$home_owner" != UNKNOWN ] || home_owner="user $home_uid"
            refuse_early "running as root in $HOME, which belongs to $home_owner" \
                "run the same command without sudo" \
                "the files in $HOME/.local/bin would belong to root; this installer needs no sudo"
        fi
    else
        dir_uid="$(owner_uid_of "$nearest")"
        if [ -n "$dir_uid" ] && [ "$dir_uid" != 0 ]; then
            dir_owner="$(owner_name_of "$nearest")"
            [ -n "$dir_owner" ] && [ "$dir_owner" != UNKNOWN ] || dir_owner="user $dir_uid"
            refuse_early "running as root in $nearest, which belongs to $dir_owner" \
                "run the same command without sudo" \
                "the files in $install_dir would belong to root; this installer needs no sudo"
        fi
    fi
}

# The folder must be one this user can write, and each file a file.
check_folder() {
    resolve_install_dir
    other="add -s -- --prefix DIR for a folder you own"
    if [ -e "$install_dir" ] && [ ! -d "$install_dir" ]; then
        refuse_early "$(short "$install_dir") exists and is not a folder" "$other"
    fi
    nearest="$install_dir"
    while [ ! -e "$nearest" ] && [ -n "${nearest%/*}" ]; do
        nearest="${nearest%/*}"
    done
    [ -n "$nearest" ] || nearest="/"
    check_root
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

# True when FILE is a regular executable file that reports a Writfold version
# for NAME.
is_writfold_bin() {
    [ -f "$2" ] && [ ! -L "$2" ] && [ -x "$2" ] || return 1
    case "$(version_of "$2")" in
        "$1 "[0-9]*) return 0 ;;
    esac
    return 1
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

size_of() {
    [ "$pinned" = yes ] || return 0
    case "$1" in
        writfold) printf '%s' "$WRITFOLD_DEFAULT_SIZE" ;;
        writfold-agent) printf '%s' "$WRITFOLD_DEFAULT_AGENT_SIZE" ;;
        writfold-crawl) printf '%s' "$WRITFOLD_DEFAULT_CRAWL_SIZE" ;;
    esac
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

# Available KiB in DIR from `df -Pk`, or empty if df is unavailable.
free_kib_of() {
    have df || return 0
    [ -d "$1" ] || return 0
    fk_val="$(df -Pk "$1" 2>/dev/null | awk 'NR == 2 { print $4 }')"
    case "$fk_val" in
        ""|*[!0-9]*) return 0 ;;
    esac
    printf '%s' "$fk_val"
}

# Check free disk space in TMPDIR and the install folder for NEED_BYTES before
# making any network request.
check_space_for() {
    cs_bytes="$1"
    [ -n "$cs_bytes" ] && [ "$cs_bytes" -gt 0 ] 2>/dev/null || return 0
    cs_need_kib=$(( (cs_bytes + 1023) / 1024 ))
    cs_tmp="${TMPDIR:-/tmp}"
    cs_tmp_avail="$(free_kib_of "$cs_tmp")"
    if [ -n "$cs_tmp_avail" ] && [ "$cs_tmp_avail" -lt "$cs_need_kib" ]; then
        cs_avail_bytes=$((cs_tmp_avail * 1024))
        if [ "${optional_crawl:-no}" = yes ]; then
            refuse "not enough free space in $(short "$cs_tmp") (needs $(mib_of "$cs_bytes"), $(mib_of "$cs_avail_bytes") free)" \
                "free some space there, or set TMPDIR to a folder with more room" \
                "$(as_it_was)"
        fi
        refuse_early "not enough free space in $(short "$cs_tmp") (needs $(mib_of "$cs_bytes"), $(mib_of "$cs_avail_bytes") free)" \
            "free some space there, or set TMPDIR to a folder with more room"
    fi
    cs_inst_dir="$install_dir"
    [ -d "$cs_inst_dir" ] || cs_inst_dir="$nearest"
    cs_inst_avail="$(free_kib_of "$cs_inst_dir")"
    if [ -n "$cs_inst_avail" ] && [ "$cs_inst_avail" -lt "$cs_need_kib" ]; then
        cs_avail_bytes=$((cs_inst_avail * 1024))
        if [ "${optional_crawl:-no}" = yes ]; then
            refuse "not enough free space in $(short "$install_dir") (needs $(mib_of "$cs_bytes"), $(mib_of "$cs_avail_bytes") free)" \
                "free some space there, or add -s -- --prefix DIR for another folder" \
                "$(as_it_was)"
        fi
        refuse_early "not enough free space in $(short "$install_dir") (needs $(mib_of "$cs_bytes"), $(mib_of "$cs_avail_bytes") free)" \
            "free some space there, or add -s -- --prefix DIR for another folder"
    fi
}

check_space() {
    [ "$dry_run" = no ] || return 0
    [ "$pinned" = yes ] || return 0
    cs_sum=0
    for name in $files; do
        cs_sz="$(size_of "$name")"
        [ -z "$cs_sz" ] || cs_sum=$((cs_sum + cs_sz))
    done
    check_space_for "$cs_sum"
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

# Each file beside its size (when pinned) and what it is; when one does not
# fit, what it is goes on its own row under it.
plan_files() {
    size_w=0
    if [ "$pinned" = yes ]; then
        for name in $files; do
            pf_s="$(mib_of "$(size_of "$name")")"
            [ "${#pf_s}" -le "$size_w" ] || size_w="${#pf_s}"
        done
    fi
    beside=yes
    for name in $files; do
        says="$(says_of "$name")"
        if [ "$pinned" = yes ]; then
            [ $((2 + 17 + size_w + 2 + ${#says})) -le "$width" ] || beside=no
        else
            [ $((2 + 17 + ${#says})) -le "$width" ] || beside=no
        fi
    done
    for name in $files; do
        pad="$(printf '%-17s' "$name")"
        says="$(says_of "$name")"
        if [ "$pinned" = yes ]; then
            pf_sz="$(printf "%${size_w}s" "$(mib_of "$(size_of "$name")")")"
            if [ "$beside" = yes ]; then
                row "  $pad$pf_sz  " "  $C_BOLD$name$C_OFF${pad#"$name"}$pf_sz  " $((21 + size_w)) "$C_DIM" "$says"
            else
                printf '  %s%s%s\n' "$C_BOLD$name$C_OFF" "${pad#"$name"}" "$pf_sz"
                more "$C_DIM" "$says"
            fi
        elif [ "$beside" = yes ]; then
            row "  $pad" "  $C_BOLD$name$C_OFF${pad#"$name"}" 19 "$C_DIM" "$says"
        else
            printf '  %s\n' "$C_BOLD$name$C_OFF"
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
    [ "$pinned" = yes ] || checked=" $SEP checked against its own .sha256 files only"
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
    if [ "$is_root" = yes ]; then
        if [ "$prefix_given" = yes ]; then
            whom="as root"
        else
            whom="for root alone"
        fi
    fi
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
    if [ "$plugin" = yes ]; then
        listed runs "$MARKETPLACE_CMD"
        listed "" "$PLUGIN_CMD"
        listed "" "claude writes under $(short "$claude_dir")"
    fi
    if [ "$mode" = fresh ] && [ "$core" = no ] && [ "$assume_yes" = no ] && [ -n "$offered" ]; then
        listed offers "on a terminal, after the install, each only if you tick it:"
        for id in $offered; do
            case "$id" in
                plugin) listed "" "Claude Code plugin  claude writes under $(short "$claude_dir")" ;;
                crawl)
                    dr_csz=""
                    [ "$pinned" = no ] || dr_csz=" $SEP $(mib_of "$WRITFOLD_DEFAULT_CRAWL_SIZE")"
                    listed "" "the crawler  $(short "$install_dir/writfold-crawl")$dr_csz" ;;
                path) listed "" "PATH  one line at the end of $(short "$path_rc_file")" ;;
            esac
        done
    fi
    row "  " "  " 2 "$C_DIM" "nothing else is read or written"
    sub "$C_GOOD" "dry run $SEP nothing was downloaded and nothing was written"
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

# download NAME URL FILE [EXPECTED_SIZE]: or refuse, saying which way it failed.
download() {
    dl_name="$1"; dl_url="$2"; dl_file="$3"; dl_size="${4:-}"
    if [ -n "$dl_size" ]; then
        start_watcher "$dl_name" "$dl_file" "$dl_size"
    fi
    code=0
    fetch "$dl_url" "$dl_file" || code=$?
    stop_watcher
    [ "$code" != 0 ] || return 0
    reason="$(clean "$(sed -n '/./p' "$TMP_DIR/err" 2>/dev/null | tail -n 1)")"
    reason="$(printf '%s' "$reason" | sed 's/^curl: ([0-9]*) /curl: /')"
    [ -n "$reason" ] || reason="$DOWNLOADER exited with $code"
    file_row "$C_BAD" "$dl_name" "$C_BAD" "not downloaded"
    case "$DOWNLOADER:$code:$reason" in
        curl:23:*|wget:3:*|*"No space left"*)
            refuse "a download could not be written ($reason)" \
                "free some space in ${TMPDIR:-/tmp}, or set TMPDIR, then run the same command again" \
                "$(as_it_was)" ;;
        *"error: 404"*|*"ERROR 404"*|*" 404 "*)
            if [ "$dl_name" = writfold ]; then
                refuse "there is no release v$version" \
                    "see the versions at github.com/$REPO/releases" "$dl_url" "$(as_it_was)"
            fi
            without="run it again with $(nb "-s -- --core --version $version") for Core alone"
            [ "$dl_name" = writfold-agent ] || without="run it again without --crawl"
            refuse "release v$version has no $dl_name" "$without" "$dl_url" "$(as_it_was)" ;;
    esac
    refuse "the download failed ($reason)" "check the network, then run the same command again" \
        "$dl_url" "$(as_it_was)"
}

# check_file NAME: check length before hashing, then check SHA-256 against
# the release .sha256 file and, for the pinned version, the script's pin.
check_file() {
    asset="$TMP_DIR/$1"
    report="run it again; if it fails again, report it at $(nb "github.com/$REPO/issues")"
    if [ "${optional_crawl:-no}" = yes ]; then
        keep_out="writfold-crawl was not installed; Writfold stays installed in $(short "$install_dir"), and the download is deleted."
    else
        keep_out="nothing was installed, and the downloads are deleted. Do not install this file by hand."
    fi
    expected_size="$(size_of "$1")"
    if [ -n "$expected_size" ]; then
        actual_size="$(file_bytes "$asset")"
        if [ "$actual_size" != "$expected_size" ]; then
            file_row "$C_BAD" "$1" "$C_BAD" "wrong size"
            refuse "$1 is not the size release v$version describes" "$report" \
                "expected  $expected_size bytes ($(mib_of "$expected_size"))" \
                "received  $actual_size bytes ($(mib_of "$actual_size"))" \
                "expected is what this installer carries for v$version" "$keep_out"
        fi
    fi
    expected="$(awk 'NR == 1 { print $1 }' "$asset.sha256" | tr 'A-F' 'a-f')"
    case "$expected" in
        *[!0-9a-f]*) expected="" ;;
    esac
    actual="$(sha256_of "$asset")"
    pin="$(pin_of "$1")"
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
            "expected  $wanted" "received  $actual" "$why" "$keep_out"
    fi
    printf '%s\n' "$actual" >"$asset.ok"
    file_row "$C_GOOD" "$1" "$C_DIM" "verified $SEP sha256 $(ends "$actual")"
}

fetch_one() {
    fo_name="$1"
    fo_url="$base/v$version/$fo_name-$PLATFORM_SUFFIX"
    fo_size="$(size_of "$fo_name")"
    if [ -z "$fo_size" ]; then
        arriving_row "$fo_name" downloading
    fi
    download "$fo_name" "$fo_url.sha256" "$TMP_DIR/$fo_name.sha256"
    download "$fo_name" "$fo_url" "$TMP_DIR/$fo_name" "$fo_size"
    check_file "$fo_name"
}

fetch_files() {
    stage=install
    make_tmp
    for name in $files; do
        fetch_one "$name"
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
        rc_size=""
        if [ "$pinned" = yes ]; then
            rc_bytes=0
            for name in $files; do
                rc_bytes=$((rc_bytes + $(size_of "$name")))
            done
            rc_size=" $SEP $(mib_of "$rc_bytes")"
        fi
        sub "$C_GOOD" "installed $SEP $(files_word "$total")$rc_size $SEP $runs from $where"
    fi
    for name in $files; do
        said="$(clean "$(version_of "$install_dir/$name")")"
        case "$said" in
            *"$version"*) ;;
            *) sub "$C_WARN" "asked for $version, but $name --version says '$said'" ;;
        esac
    done
}

# ---- PATH helpers --------------------------------------------------------

on_path() {
    case ":${PATH:-}:" in
        *":$install_dir:"*) return 0 ;;
    esac
    return 1
}

# The install folder formatted for double quotes in a shell startup file.
path_shown() {
    case "$install_dir" in
        "${HOME:-/nonexistent}"/*)
            printf '$HOME/%s' "$(printf '%s' "${install_dir#"$HOME"/}" | sed 's/[\\"$`]/\\&/g')" ;;
        *)
            printf '%s' "$install_dir" | sed 's/[\\"$`]/\\&/g' ;;
    esac
}

# The line that puts the folder on PATH, for the login shell.
path_line() {
    shown="$(path_shown)"
    case "${SHELL:-}" in
        */fish|fish) nb "fish_add_path \"$shown\"" ;;
        *) nb "export PATH=\"$shown:\$PATH\"" ;;
    esac
}

# The line appended to bash/zsh startup files when the PATH row is ticked.
path_rc_line() {
    printf 'export PATH="%s:$PATH"  %s' "$(path_shown)" "$PATH_MARKER"
}

# Sets path_rc_file when the login shell is bash or zsh and a startup path can
# be named; sets path_can_offer=yes when the folder is not on PATH and the
# startup file does not already name it.
detect_path_offer() {
    path_rc_file=""; path_can_offer=no
    case "${SHELL:-}" in
        */bash|bash) [ -z "${HOME:-}" ] || path_rc_file="$HOME/.bashrc" ;;
        */zsh|zsh)
            if [ -n "${ZDOTDIR:-}" ]; then
                path_rc_file="$ZDOTDIR/.zshrc"
            elif [ -n "${HOME:-}" ]; then
                path_rc_file="$HOME/.zshrc"
            fi ;;
    esac
    [ -n "$path_rc_file" ] || return 0
    ! on_path || return 0
    if [ -f "$path_rc_file" ]; then
        if grep -qF -- "$install_dir" "$path_rc_file" 2>/dev/null \
            || grep -qF -- "$(path_shown)" "$path_rc_file" 2>/dev/null \
            || grep -qF -- "$(short "$install_dir")" "$path_rc_file" 2>/dev/null; then
            return 0
        fi
    fi
    path_can_offer=yes
}

# ---- The optional list ---------------------------------------------------

# Sets offered (the candidate row ids in order), list_plan (ask or no),
# plugin_plan (run or no), and left_why (why the list is not asked).
plan_optional() {
    if [ -n "${CLAUDE_CONFIG_DIR:-}" ]; then
        claude_dir="$CLAUDE_CONFIG_DIR"
    else
        claude_dir="${HOME:-}/.claude"
    fi
    claude_here=no
    ! have claude || claude_here=yes
    detect_path_offer

    plugin_plan=no
    [ "$plugin" != yes ] || plugin_plan=run

    offered=""
    if [ "$mode" = fresh ]; then
        if [ "$claude_here" = yes ] && [ "$plugin" = ask ]; then
            offered="$offered${offered:+ }plugin"
        fi
        if [ "$crawl" = no ] && [ ! -e "$install_dir/writfold-crawl" ]; then
            offered="$offered${offered:+ }crawl"
        fi
        if [ "$path_can_offer" = yes ]; then
            offered="$offered${offered:+ }path"
        fi
    fi

    list_plan=no; left_why=""
    if [ "$mode" != fresh ] || [ -z "$offered" ]; then
        :
    elif [ "$core" = yes ]; then
        left_why="Core alone"
    elif [ "$assume_yes" = yes ]; then
        left_why="--yes was given"
    elif [ "${TERM:-}" = dumb ]; then
        left_why="TERM is dumb"
    elif [ "$out_tty" = yes ] && (: </dev/tty) 2>/dev/null; then
        list_plan=ask
    else
        left_why="there is no terminal"
    fi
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

# Install the crawler after it was ticked in the optional list, using the same
# download, check, stage and rename path as the main install.
run_optional_crawl() {
    optional_crawl=yes
    make_tmp
    : >"$TMP_DIR/staged"
    if [ "$pinned" = yes ]; then
        check_space_for "$WRITFOLD_DEFAULT_CRAWL_SIZE"
    fi
    fetch_one writfold-crawl
    stage_file writfold-crawl
    if [ -f "$TMP_DIR/writfold-crawl.staged" ]; then
        held=""
        trap 'held=130' INT
        trap 'held=143' HUP TERM
        staged="$(cat "$TMP_DIR/writfold-crawl.staged")"
        if ! (trap '' INT HUP TERM; exec mv -f "$staged" "$install_dir/writfold-crawl"); then
            refuse "could not rename into $(short "$install_dir/writfold-crawl")" \
                "look at that path, then run the same command again" "$(as_it_was)"
        fi
        trap 'on_signal 130' INT
        trap 'on_signal 143' HUP TERM
        [ -z "$held" ] || on_signal "$held"
    fi
    optional_crawl=no
    crawl_added=yes
    files="$files writfold-crawl"
    rc_sz=""
    [ "$pinned" = no ] || rc_sz=" $SEP $(mib_of "$WRITFOLD_DEFAULT_CRAWL_SIZE")"
    sub "$C_GOOD" "installed $SEP 1 file$rc_sz $SEP runs from $(short "$install_dir") $SEP ticked by you"
    said="$(clean "$(version_of "$install_dir/writfold-crawl")")"
    case "$said" in
        *"$version"*) ;;
        *) sub "$C_WARN" "asked for $version, but writfold-crawl --version says '$said'" ;;
    esac
}

# Append the one PATH line to the shell startup file after the user ticked PATH.
run_path() {
    rp_line="$(path_rc_line)"
    if (
        if [ -s "$path_rc_file" ] && [ -n "$(tail -c 1 "$path_rc_file" 2>/dev/null)" ]; then
            printf '\n%s\n' "$rp_line" >>"$path_rc_file"
        else
            printf '%s\n' "$rp_line" >>"$path_rc_file"
        fi
    ) 2>/dev/null; then
        file_row "$C_GOOD" "PATH" "" ""
        sub "$C_DIM" "$(nb "$rp_line")"
        sub "$C_GOOD" "added $SEP the last line of $(short "$path_rc_file") $SEP ticked by you"
        path_added=yes
    else
        file_row "$C_BAD" "PATH" "" ""
        sub "$C_BAD" "$G_NO not added: could not write to $(short "$path_rc_file")"
        more "" "Writfold is installed. Add this line to $(short "$path_rc_file") yourself:"
        more "" "$(nb "$rp_line")"
        status=1
    fi
}

# Hand the candidate rows to `writfold-agent choose` and read back ticked ids.
# The script reads no key and sets no terminal mode.
run_choose() {
    make_tmp
    set -- choose \
        --title "Optional" \
        --lead "Writfold is installed. Add anything else?" \
        --note "None of these is needed to start."
    for id in $offered; do
        case "$id" in
            plugin)
                set -- "$@" \
                    --row plugin "Claude Code plugin" "hooks and skills, so Claude Code works under a project's rules" \
                    --does plugin runs "$MARKETPLACE_CMD" \
                    --does plugin runs "$PLUGIN_CMD" \
                    --does plugin writes "Claude Code's own records under $(short "$claude_dir"); this installer writes nothing there" ;;
            crawl)
                rc_csz=""
                [ "$pinned" = no ] || rc_csz=", $(mib_of "$WRITFOLD_DEFAULT_CRAWL_SIZE")"
                set -- "$@" \
                    --row crawl "The crawler" "fetches web pages into a snapshot store a KB can cite" \
                    --does crawl fetches "writfold-crawl${rc_csz}, checked by SHA-256 as the others were" \
                    --does crawl writes "$(short "$install_dir/writfold-crawl")" ;;
            path)
                set -- "$@" \
                    --row path "PATH" "so that a new terminal finds \`writfold\`" \
                    --does path adds "$(path_rc_line)" \
                    --does path to "the end of $(short "$path_rc_file"), once; nothing else in the file changes" \
                    --does path why "$(short "$install_dir") is not on your PATH now" ;;
        esac
    done
    choose_held=""
    trap 'choose_held=130' INT
    trap 'choose_held=143' HUP TERM
    choose_rc=0
    "$install_dir/writfold-agent" "$@" </dev/null >"$TMP_DIR/chosen" 2>"$TMP_DIR/choose.err" || choose_rc=$?
    trap 'on_signal 130' INT
    trap 'on_signal 143' HUP TERM
    if [ "$choose_rc" = 130 ] || [ "$choose_held" = 130 ]; then
        sub "$C_AMBER" "stopped by you $SEP Writfold is installed $SEP nothing optional was added"
        exit 130
    fi
    if [ "$choose_held" = 143 ]; then
        on_signal 143
    fi
    if [ "$choose_rc" != 0 ]; then
        left_why="the list could not be drawn"
        left_row
        return 0
    fi

    pick_plugin=no; pick_crawl=no; pick_path=no; picked_any=no
    while IFS= read -r picked; do
        [ -n "$picked" ] || continue
        case " $offered " in
            *" $picked "*)
                case "$picked" in
                    plugin) pick_plugin=yes; picked_any=yes ;;
                    crawl) pick_crawl=yes; picked_any=yes ;;
                    path) pick_path=yes; picked_any=yes ;;
                esac ;;
            *)
                sub "$C_WARN" "ignored unknown choice from list: $(clean "$picked")" ;;
        esac
    done <"$TMP_DIR/chosen"

    if [ "$picked_any" = no ]; then
        left_row
        return 0
    fi
    [ "$pick_plugin" = no ] || run_plugin "ticked by you"
    [ "$pick_crawl" = no ] || run_optional_crawl
    [ "$pick_path" = no ] || run_path
}

# The row that names what was not added, and the flag for it.
left_row() {
    [ "$mode" = fresh ] || return 0
    with_plugin=no; with_crawl=no
    [ "$plugin" = no ] || [ "$claude_here" = no ] || [ "${plugin_added:-no}" = yes ] || with_plugin=yes
    [ -e "$install_dir/writfold-crawl" ] || with_crawl=yes
    if [ -n "$left_why" ] && { [ "$with_plugin" = yes ] || [ "$with_crawl" = yes ]; }; then
        list=""
        [ "$with_plugin" = no ] || list="the Claude Code plugin (--plugin)"
        [ "$with_crawl" = no ] || list="$list${list:+ $SEP }the crawler (--crawl)"
        sub "$C_DIM" "not asked, $left_why: $list"
        return 0
    fi
    if [ "$with_plugin$with_crawl" = yesyes ]; then
        flags="$(nb "-s -- --plugin"), or --crawl"
    elif [ "$with_plugin" = yes ]; then
        flags="$(nb "-s -- --plugin")"
    elif [ "$with_crawl" = yes ] && [ "${plugin_added:-no}" = no ]; then
        flags="$(nb "-s -- --crawl")"
    else
        [ "$list_plan" = ask ] || return 0
        sub "$C_DIM" "nothing optional was added"
        return 0
    fi
    sub "$C_DIM" "nothing optional was added $SEP later: the same command with $flags"
}

optional_step() {
    plugin_added=no; crawl_added=no; path_added=no
    if [ "$plugin_plan" = run ]; then
        run_plugin "asked for with --plugin"
    fi
    if [ "$list_plan" = ask ]; then
        run_choose
    elif [ "$plugin_plan" = no ]; then
        left_row
    fi
}

# ---- Uninstall -----------------------------------------------------------

kept_row() {
    kr_pad="$(printf '%-20s' "$1")"
    if [ $((6 + 20 + ${#3})) -le "$width" ]; then
        row "      $kr_pad" "      $C_DIM$kr_pad$C_OFF" 26 "$2" "$3"
    else
        row "      " "      " 6 "$C_DIM" "$1"
        row "        " "        " 8 "$2" "$3"
    fi
}

run_uninstall() {
    resolve_install_dir
    title=" $SEP uninstall"
    [ "$dry_run" = no ] || title="$title $SEP dry run"
    head_row "Writfold" " $version" "$title"

    if [ ! -d "$install_dir" ]; then
        sub "$C_DIM" "nothing to remove in $(short "$install_dir")"
        exit 0
    fi

    un_found=""; un_other=""
    for name in writfold writfold-agent writfold-crawl; do
        un_p="$install_dir/$name"
        if is_writfold_bin "$name" "$un_p"; then
            un_found="$un_found${un_found:+ }$name"
        elif [ -e "$un_p" ] || [ -L "$un_p" ]; then
            un_other="$un_other${un_other:+ }$name"
        fi
    done

    if [ -z "$un_found" ] && [ -z "$un_other" ]; then
        sub "$C_DIM" "nothing to remove in $(short "$install_dir")"
        exit 0
    fi

    if [ -n "$un_found" ] && [ "$dry_run" = no ] && [ ! -w "$install_dir" ]; then
        refuse_early "$(short "$install_dir") is not a folder $(id -un) can write" \
            "add -s -- --prefix DIR for another folder" \
            "this installer never uses sudo"
    fi

    if [ -n "$un_found" ]; then
        un_list=""
        for name in $un_found; do
            un_list="$un_list${un_list:+, }$name"
        done
        sub "$C_DIM" "removes from $(short "$install_dir"): $un_list"
        sub "$C_DIM" "keeps what you made: your sign-in and settings, your KBs, the Claude Code plugin, the PATH line"
    fi

    un_count=0; un_bytes=0
    for name in writfold writfold-agent writfold-crawl; do
        un_p="$install_dir/$name"
        case " $un_found " in
            *" $name "*)
                un_bytes=$((un_bytes + $(file_bytes "$un_p")))
                un_count=$((un_count + 1))
                if [ "$dry_run" = yes ]; then
                    file_row "$C_GOOD" "$name" "$C_DIM" "would remove $(short "$un_p")"
                else
                    rm -f "$un_p" || refuse "could not remove $(short "$un_p")" \
                        "check permissions on $(short "$install_dir")"
                    file_row "$C_GOOD" "$name" "$C_DIM" "removed $(short "$un_p")"
                fi ;;
            *)
                case " $un_other " in
                    *" $name "*)
                        file_row "$C_WARN" "$name" "$C_WARN" "left $SEP not Writfold" ;;
                esac ;;
        esac
    done

    if [ "$un_count" -eq 0 ]; then
        sub "$C_DIM" "nothing removed $SEP no Writfold files in $(short "$install_dir")"
        exit 0
    fi

    if [ "$dry_run" = yes ]; then
        sub "$C_GOOD" "dry run $SEP would remove $(files_word "$un_count") $SEP $(mib_of "$un_bytes") $SEP nothing was removed"
    else
        sub "$C_GOOD" "removed $SEP $(files_word "$un_count") $SEP $(mib_of "$un_bytes")"
    fi

    sub "$C_DIM" "kept $SEP to remove them yourself:"
    un_cfg="${XDG_CONFIG_HOME:-${HOME:-}/.config}/writfold"
    un_state="${XDG_STATE_HOME:-${HOME:-}/.local/state}/writfold"
    kept_row "sign-in, settings" "" "$(nb "rm -r") $(short "$un_cfg") $(short "$un_state")"
    kept_row "the plugin" "" "$(nb "$PLUGIN_UNINSTALL_CMD")"
    for un_rc in "${HOME:-}/.bashrc" "${ZDOTDIR:-${HOME:-}}/.zshrc"; do
        [ -n "$un_rc" ] && [ -f "$un_rc" ] || continue
        if grep -qF -- "$PATH_MARKER" "$un_rc" 2>/dev/null; then
            kept_row "the PATH line" "" "the line of $(short "$un_rc") marked \"added by the Writfold installer\""
        fi
    done
    kept_row "your KBs" "$C_DIM" "are yours and are not listed: ~/kb, and each project's own"
    exit 0
}

# ---- The last rows -------------------------------------------------------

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
    if [ "$path_added" = yes ]; then
        next_row "open a new terminal, $step"
    else
        path_warning
        on_path || step="$(path_line)   then $step"
        next_row "$step"
    fi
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
    TMP_DIR=""; stage=start; headed=no; placed=no; status=0; line_open=no
    out_tty=no; live_cells=0; head_version=""; watch_pid=""; optional_crawl=no
    is_root=no; prefix_given=no
    trap cleanup EXIT
    trap 'on_signal 130' INT
    trap 'on_signal 143' HUP TERM
    setup_screen
    read_flags "$@"
    if [ "$uninstall" = yes ]; then
        run_uninstall
    fi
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
    check_space
    show_plan
    if [ "$dry_run" = yes ]; then
        show_dry_run
        exit 0
    fi
    fetch_files
    stage_files
    place_files
    optional_step
    show_done
    exit "$status"
}

{ main "$@"; }
