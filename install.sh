#!/bin/sh
# Writfold installer.
#
#   curl -fsSL https://writfold.dev/install.sh | sh
#   curl -fsSL https://writfold.dev/install.sh | sh -s -- --dry-run
#   curl -fsSL https://writfold.dev/install.sh | sh -s -- --agent
#   curl -fsSL https://writfold.dev/install.sh | sh -s -- --agent --crawl
#
# It prints a plan naming every path it will touch, then:
#   1. downloads one static binary and its .sha256 file from the GitHub
#      release into a fresh temporary directory (with --agent, also the
#      native harness, writfold-agent, and its .sha256 file);
#   2. verifies the SHA-256 of every download before anything is installed;
#   3. writes the binary to ~/.local/bin/writfold (temporary file in that
#      directory, then an atomic rename); with --agent, writfold-agent goes
#      next to it the same way, and with --crawl so does the crawler,
#      writfold-crawl; nothing is installed unless every binary verifies;
#   4. optionally registers the Claude Code plugin by running the `claude`
#      CLI, which writes into Claude Code's configuration directory
#      ($CLAUDE_CONFIG_DIR, else ~/.claude). This step is never run unless
#      you answer "y" on the terminal or pass --plugin; when CLAUDE_CONFIG_DIR
#      is set it is not even offered, only run with --plugin.
#
# It never uses sudo and never edits shell startup files.
# Run with --help for the options. Linux x86_64 (including WSL2) only.
#
# Everything runs from main(), called on the last line, so a download that
# is cut short defines functions and then stops without running anything.

set -eu

# The release installed by default. The website's release step rewrites
# these four lines together (see the release notes for the site).
WRITFOLD_DEFAULT_VERSION="0.6.0-dev.89"
WRITFOLD_DEFAULT_SHA256="3cfee42c764a971abc1a9634afadcdd75fbe5a51721094eddc0743aba691a89c"
WRITFOLD_DEFAULT_AGENT_SHA256="cafaf422eb52070cd98619026a3bba2721dc35165196036fb6977c95563a3514"
WRITFOLD_DEFAULT_CRAWL_SHA256="7051161b79a1a6e675f7dbc64a15d97e3467c2782c26af8c536697b6be5dfacf"

REPO="writfold-dev/writfold"
ASSET="writfold-x86_64-linux-musl"
BIN="writfold"
AGENT_ASSET="writfold-agent-x86_64-linux-musl"
AGENT_BIN="writfold-agent"
CRAWL_ASSET="writfold-crawl-x86_64-linux-musl"
CRAWL_BIN="writfold-crawl"
MARKETPLACE_CMD="claude plugin marketplace add writfold-dev/writfold"
PLUGIN_CMD="claude plugin install writfold@writfold"

TMP_DIR=""

say() {
    printf '%s\n' "$*"
}

row() {
    printf '  %-10s %s\n' "$1" "$2"
}

detail() {
    printf '      %s\n' "$*"
}

warn() {
    printf 'writfold-install: warning: %s\n' "$*" >&2
}

die() {
    printf 'writfold-install: error: %s\n' "$*" >&2
    exit 1
}

cleanup() {
    # Staged files are listed in $TMP_DIR/staged, one path per line.
    if [ -n "$TMP_DIR" ] && [ -f "$TMP_DIR/staged" ]; then
        while IFS= read -r staged_file; do
            [ -z "$staged_file" ] || rm -f "$staged_file"
        done <"$TMP_DIR/staged"
    fi
    [ -z "$TMP_DIR" ] || rm -rf "$TMP_DIR"
}

usage() {
    cat <<EOF
Writfold installer (Linux x86_64, including WSL2)

Usage:
  curl -fsSL https://writfold.dev/install.sh | sh
  curl -fsSL https://writfold.dev/install.sh | sh -s -- [options]
  sh install.sh [options]

Options:
  --dry-run        Print the plan and exit. Downloads and writes nothing.
  --version V      Install release V instead of the default ($WRITFOLD_DEFAULT_VERSION).
  --prefix DIR     Directory to put the binary in; the file is DIR/$BIN.
                   Default: \$HOME/.local/bin
  --agent          Also install the native harness, $AGENT_BIN, into the same
                   directory, verified the same way. Nothing is installed
                   unless every binary verifies.
  --crawl          Also install the crawler, $CRAWL_BIN, into the same
                   directory, verified the same way.
  --plugin         Also register the Claude Code plugin, without asking.
  --no-plugin      Never run the plugin step and never ask about it.
  --yes            Do not prompt. Installs the binary (and $AGENT_BIN with
                   --agent); the plugin step runs only if --plugin is also given.
  --help           Show this help.

Environment:
  WRITFOLD_VERSION        Same as --version.
  WRITFOLD_INSTALL_DIR    Same as --prefix.
  WRITFOLD_AGENT=1        Same as --agent.
  WRITFOLD_CRAWL=1        Same as --crawl.
  WRITFOLD_DOWNLOAD_BASE  Replace https://github.com/$REPO/releases/download
                          (a mirror, or a local server for testing).

With no terminal to ask on (CI, a pipe with no tty), the binary is installed
and the plugin step is skipped unless --plugin is given. $AGENT_BIN is
installed only with --agent (or WRITFOLD_AGENT=1), and $CRAWL_BIN only with
--crawl (or WRITFOLD_CRAWL=1); neither is ever asked about. The plugin step makes
Claude Code write under its configuration directory ($CLAUDE_CONFIG_DIR, else
~/.claude); when CLAUDE_CONFIG_DIR is set, the step runs only with --plugin.
EOF
}

have() {
    command -v "$1" >/dev/null 2>&1
}

# True when there is a terminal a question can be asked on. Under
# `curl | sh` standard input is the script itself, so prompts use /dev/tty.
have_tty() {
    ( : </dev/tty ) 2>/dev/null
}

# ask QUESTION DEFAULT(y|n): 0 for yes, 1 for no.
ask() {
    printf '%s ' "$1" >/dev/tty
    answer=""
    read -r answer </dev/tty || answer=""
    case "$answer" in
        y|Y|yes|Yes|YES) return 0 ;;
        n|N|no|No|NO) return 1 ;;
        "") [ "$2" = y ] ;;
        *) return 1 ;;
    esac
}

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
            wget -q -O "$2" "$1" ;;
    esac
}

sha256_of() {
    if [ "$HASHER" = sha256sum ]; then
        sha256sum "$1"
    else
        shasum -a 256 "$1"
    fi | awk '{ print $1 }'
}

is_sha256() {
    case "$1" in
        *[!0-9a-f]*) return 1 ;;
    esac
    [ "${#1}" -eq 64 ]
}

# First line of `FILE --version`, or nothing if it does not run.
version_of() {
    "$1" --version </dev/null 2>/dev/null | sed -n '1p'
}

# download_asset ASSET: fetch ASSET and ASSET.sha256 into $TMP_DIR.
download_asset() {
    da_url="$base/v$version/$1"
    detail "$da_url.sha256"
    fetch "$da_url.sha256" "$TMP_DIR/$1.sha256" \
        || die "could not download $da_url.sha256 (is $version a published release?). Nothing was installed."
    detail "$da_url"
    fetch "$da_url" "$TMP_DIR/$1" \
        || die "could not download $da_url. Nothing was installed."
    [ -s "$TMP_DIR/$1" ] || die "the downloaded file $1 is empty. Nothing was installed."
    detail "received $(wc -c <"$TMP_DIR/$1" | tr -d ' ') bytes"
}

# verify_asset NAME ASSET PIN: check the download against its release
# .sha256 file and, when PIN is not empty, against the pinned checksum.
# Sets VERIFIED to the SHA-256 on success; dies otherwise.
verify_asset() {
    va_expected="$(awk 'NR == 1 { print $1 }' "$TMP_DIR/$2.sha256" | tr 'A-F' 'a-f')"
    is_sha256 "$va_expected" \
        || die "the $2.sha256 file does not start with a SHA-256 checksum. Nothing was installed."
    va_actual="$(sha256_of "$TMP_DIR/$2")"
    is_sha256 "$va_actual" || die "could not compute the SHA-256 of the download. Nothing was installed."
    detail "release .sha256  $va_expected"
    detail "downloaded file  $va_actual"
    [ "$va_actual" = "$va_expected" ] \
        || die "checksum mismatch: $1 is not the one the release's .sha256 file describes. Nothing was installed."
    if [ -n "$3" ]; then
        detail "installer's pin  $3"
        [ "$va_actual" = "$3" ] \
            || die "checksum mismatch: $1 is not the one this installer pins for $version. Nothing was installed."
    fi
    detail "match"
    VERIFIED="$va_actual"
}

# stage_asset NAME ASSET DEST SHA: write the verified download next to DEST,
# check the copy and run it with --version. Sets STAGE_PATH (empty when DEST
# already holds identical bytes) and STAGE_VERSION. Does not rename.
stage_asset() {
    STAGE_PATH=""
    if [ -f "$3" ] && [ "$(sha256_of "$3")" = "$4" ]; then
        detail "the file already there ($3) is identical (same SHA-256); left as it is"
        STAGE_VERSION="$(version_of "$3" || true)"
        return 0
    fi
    if [ ! -d "$install_dir" ]; then
        detail "creating $install_dir"
        mkdir -p "$install_dir" || die "could not create $install_dir. Nothing was installed."
    fi
    sa_staged="$(mktemp "$install_dir/.writfold-install.XXXXXX")" \
        || die "could not write in $install_dir. Nothing was installed."
    printf '%s\n' "$sa_staged" >>"$TMP_DIR/staged"
    detail "writing $sa_staged"
    cat "$TMP_DIR/$2" >"$sa_staged" || die "could not write $sa_staged. Nothing was installed."
    chmod 755 "$sa_staged"
    [ "$(sha256_of "$sa_staged")" = "$4" ] \
        || die "the copy in $install_dir does not match the verified download. Nothing was installed."
    STAGE_VERSION="$(version_of "$sa_staged" || true)"
    [ -n "$STAGE_VERSION" ] \
        || die "the verified $1 does not run here ($sa_staged --version failed). $3 was left as it was."
    detail "it runs and reports: $STAGE_VERSION"
    STAGE_PATH="$sa_staged"
}

# place_asset STAGED DEST: the atomic rename (nothing to do when STAGED is empty).
place_asset() {
    [ -n "$1" ] || return 0
    detail "renaming it to $2"
    mv -f "$1" "$2" || die "could not rename into $2; it was left as it was."
}

# report_change OLD NEW DEST
report_change() {
    if [ -z "$1" ]; then
        detail "installed: $2"
    elif [ "$1" = "$2" ]; then
        detail "installed: $2 (same version as before)"
    else
        detail "installed: $1 -> $2"
    fi
    case "$2" in
        *"$version"*) ;;
        *) warn "asked for $version, but $3 --version reports '$2'" ;;
    esac
}

print_plugin_commands() {
    detail "$MARKETPLACE_CMD"
    detail "$PLUGIN_CMD"
}

main() {
    version="${WRITFOLD_VERSION:-}"
    install_dir="${WRITFOLD_INSTALL_DIR:-}"
    base="${WRITFOLD_DOWNLOAD_BASE:-https://github.com/$REPO/releases/download}"
    plugin=ask
    agent=no
    case "${WRITFOLD_AGENT:-}" in
        1|yes|true) agent=yes ;;
    esac
    crawl=no
    case "${WRITFOLD_CRAWL:-}" in
        1|yes|true) crawl=yes ;;
    esac
    assume_yes=no
    dry_run=no

    while [ $# -gt 0 ]; do
        case "$1" in
            --dry-run) dry_run=yes ;;
            --yes|-y) assume_yes=yes ;;
            --agent) agent=yes ;;
            --crawl) crawl=yes ;;
            --plugin) plugin=yes ;;
            --no-plugin) plugin=no ;;
            --version)
                [ $# -ge 2 ] || die "--version needs a value"
                version="$2"; shift ;;
            --version=*) version="${1#--version=}" ;;
            --prefix)
                [ $# -ge 2 ] || die "--prefix needs a directory"
                install_dir="$2"; shift ;;
            --prefix=*) install_dir="${1#--prefix=}" ;;
            --help|-h) usage; exit 0 ;;
            *) die "unknown option: $1 (try --help)" ;;
        esac
        shift
    done

    # ---- Checks that touch nothing --------------------------------------

    os="$(uname -s)"
    arch="$(uname -m)"
    case "$os" in
        Linux) ;;
        Darwin)
            die "macOS is not supported. Writfold ships one build: Linux x86_64 (including WSL2)." ;;
        MINGW*|MSYS*|CYGWIN*)
            die "native Windows is not supported. Run this inside WSL2 instead." ;;
        *)
            die "unsupported operating system: $os. Writfold ships one build: Linux x86_64 (including WSL2)." ;;
    esac
    case "$arch" in
        x86_64|amd64) ;;
        *)
            die "unsupported architecture: $arch. Writfold ships one build: Linux x86_64 (including WSL2)." ;;
    esac
    platform="Linux x86_64"
    if grep -qi microsoft /proc/sys/kernel/osrelease 2>/dev/null; then
        platform="Linux x86_64 (WSL)"
    fi

    if [ -z "$version" ]; then
        version="$WRITFOLD_DEFAULT_VERSION"
        version_note="the default pinned in this installer"
    else
        version="${version#v}"
        version_note="requested"
    fi
    case "$version" in
        ""|*[!0-9A-Za-z.+-]*) die "not a version: '$version' (expected something like $WRITFOLD_DEFAULT_VERSION)" ;;
    esac
    pinned_sha=""
    if [ "$version" = "$WRITFOLD_DEFAULT_VERSION" ]; then
        pinned_sha="$WRITFOLD_DEFAULT_SHA256"
        pinned_agent_sha="$WRITFOLD_DEFAULT_AGENT_SHA256"
        pinned_crawl_sha="$WRITFOLD_DEFAULT_CRAWL_SHA256"
    else
        pinned_agent_sha=""
        pinned_crawl_sha=""
    fi

    if [ -z "$install_dir" ]; then
        [ -n "${HOME:-}" ] || die "HOME is not set; pass --prefix DIR"
        install_dir="$HOME/.local/bin"
    fi
    case "$install_dir" in
        /*) ;;
        *) install_dir="$(pwd)/$install_dir" ;;
    esac
    install_dir="${install_dir%/}"
    [ -n "$install_dir" ] || die "refusing to install into /"
    dest="$install_dir/$BIN"
    agent_dest="$install_dir/$AGENT_BIN"
    crawl_dest="$install_dir/$CRAWL_BIN"

    if have curl; then
        DOWNLOADER=curl
    elif have wget; then
        DOWNLOADER=wget
    else
        die "need curl or wget to download the release"
    fi
    if have sha256sum; then
        HASHER=sha256sum
    elif have shasum; then
        HASHER=shasum
    else
        die "need sha256sum or shasum to verify the download; refusing to install unverified"
    fi

    if [ -d "$dest" ]; then
        die "$dest is a directory; choose another --prefix"
    fi
    if [ "$agent" = yes ] && [ -d "$agent_dest" ]; then
        die "$agent_dest is a directory; choose another --prefix"
    fi
    if [ "$crawl" = yes ] && [ -d "$crawl_dest" ]; then
        die "$crawl_dest is a directory; choose another --prefix"
    fi
    if [ -e "$install_dir" ] && [ ! -d "$install_dir" ]; then
        die "$install_dir exists and is not a directory"
    fi
    if [ -d "$install_dir" ] && [ ! -w "$install_dir" ]; then
        die "$install_dir is not writable by $(id -un). This installer never uses sudo; pass --prefix DIR for a directory you own."
    fi

    old_version=""
    if [ -f "$dest" ]; then
        old_version="$(version_of "$dest" || true)"
        [ -n "$old_version" ] || old_version="an existing file that does not report a version"
    fi

    old_agent_version=""
    if [ "$agent" = yes ] && [ -f "$agent_dest" ]; then
        old_agent_version="$(version_of "$agent_dest" || true)"
        [ -n "$old_agent_version" ] || old_agent_version="an existing file that does not report a version"
    fi

    old_crawl_version=""
    if [ "$crawl" = yes ] && [ -f "$crawl_dest" ]; then
        old_crawl_version="$(version_of "$crawl_dest" || true)"
        [ -n "$old_crawl_version" ] || old_crawl_version="an existing file that does not report a version"
    fi

    if [ -n "${CLAUDE_CONFIG_DIR:-}" ]; then
        claude_dir="$CLAUDE_CONFIG_DIR"
        claude_from="from CLAUDE_CONFIG_DIR"
    else
        claude_dir="${HOME:-}/.claude"
        claude_from="the default; CLAUDE_CONFIG_DIR is not set"
    fi
    claude_path="$(command -v claude 2>/dev/null || true)"
    tty=no
    if have_tty; then
        tty=yes
    fi
    # What the plugin step will do: run, ask, or skip (with the reason).
    if [ "$plugin" = no ]; then
        plugin_action=skip; plugin_why="--no-plugin was given"
    elif [ -z "$claude_path" ]; then
        plugin_action=skip; plugin_why="the claude CLI is not on PATH"
    elif [ "$plugin" = yes ]; then
        plugin_action=run; plugin_why="--plugin was given"
    elif [ -n "${CLAUDE_CONFIG_DIR:-}" ]; then
        plugin_action=skip
        plugin_why="CLAUDE_CONFIG_DIR is set, so that directory is one something else may manage; add --plugin to run it there anyway"
    elif [ "$assume_yes" = yes ]; then
        plugin_action=skip; plugin_why="--yes installs the binary only; add --plugin to include it"
    elif [ "$tty" = yes ]; then
        plugin_action=ask; plugin_why=""
    else
        plugin_action=skip; plugin_why="there is no terminal to ask on, and it is not run unasked"
    fi

    url_bin="$base/v$version/$ASSET"
    url_sum="$url_bin.sha256"
    url_agent="$base/v$version/$AGENT_ASSET"
    url_agent_sum="$url_agent.sha256"
    url_crawl="$base/v$version/$CRAWL_ASSET"
    url_crawl_sum="$url_crawl.sha256"
    several=no
    if [ "$agent" = yes ] || [ "$crawl" = yes ]; then
        several=yes
    fi

    # ---- The plan --------------------------------------------------------

    say "Writfold installer"
    say ""
    say "Plan"
    row "version" "$version ($version_note)"
    row "platform" "$platform"
    row "download" "$url_bin"
    row "" "$url_sum"
    if [ "$agent" = yes ]; then
        row "" "$url_agent"
        row "" "$url_agent_sum"
    fi
    if [ "$crawl" = yes ]; then
        row "" "$url_crawl"
        row "" "$url_crawl_sum"
    fi
    row "" "with $DOWNLOADER, into a fresh temporary directory under ${TMPDIR:-/tmp}"
    row "" "(removed when the installer exits)"
    case "$base" in
        https://github.com/*) row "" "GitHub redirects these to its release-asset host; HTTPS only" ;;
        https://*) row "" "note: download base set by WRITFOLD_DOWNLOAD_BASE" ;;
        *) row "" "note: download base set by WRITFOLD_DOWNLOAD_BASE, and it is not HTTPS" ;;
    esac
    if [ "$several" = yes ]; then
        row "verify" "SHA-256 of every binary against the release's .sha256 files ($HASHER)"
    else
        row "verify" "SHA-256 of the binary against the release's .sha256 file ($HASHER)"
    fi
    if [ -n "$pinned_sha" ] && [ "$several" = yes ]; then
        row "" "and against the checksums pinned in this installer:"
        row "" "$BIN  $pinned_sha"
        [ "$agent" != yes ] || row "" "$AGENT_BIN  $pinned_agent_sha"
        [ "$crawl" != yes ] || row "" "$CRAWL_BIN  $pinned_crawl_sha"
    elif [ -n "$pinned_sha" ]; then
        row "" "and against the checksum pinned in this installer:"
        row "" "$pinned_sha"
    fi
    row "" "nothing is installed unless it matches"
    row "install" "$dest (mode 755)"
    if [ -n "$old_version" ]; then
        row "" "replaces: $old_version"
    else
        row "" "new file; nothing is there now"
    fi
    if [ "$agent" = yes ]; then
        row "" "$agent_dest (mode 755)"
        if [ -n "$old_agent_version" ]; then
            row "" "replaces: $old_agent_version"
        else
            row "" "new file; nothing is there now"
        fi
    fi
    if [ "$crawl" = yes ]; then
        row "" "$crawl_dest (mode 755)"
        if [ -n "$old_crawl_version" ]; then
            row "" "replaces: $old_crawl_version"
        else
            row "" "new file; nothing is there now"
        fi
    fi
    if [ "$several" = yes ]; then
        row "" "every binary is verified before any is installed"
    fi
    if [ ! -d "$install_dir" ]; then
        row "" "creates the directory $install_dir"
    fi
    row "" "written as $install_dir/.writfold-install.* first, then renamed into place"
    case "$plugin_action" in
        run) row "plugin" "will run, because $plugin_why:" ;;
        ask) row "plugin" "will ask you first (default: no). If you say yes, runs:" ;;
        skip) row "plugin" "skipped, because $plugin_why. The commands, for later:" ;;
    esac
    row "" "$MARKETPLACE_CMD"
    row "" "$PLUGIN_CMD"
    row "" "these make Claude Code write its marketplace and plugin records under"
    row "" "$claude_dir ($claude_from);"
    row "" "this installer writes nothing there itself"
    row "untouched" "shell startup files, PATH, and every path not listed above. No sudo."
    say ""

    if [ "$dry_run" = yes ]; then
        say "Dry run: nothing was downloaded and nothing was written."
        exit 0
    fi

    if [ "$assume_yes" = no ] && [ "$tty" = yes ]; then
        if ! ask "Proceed with the download and install? [Y/n]" y; then
            say "Stopped. Nothing was downloaded and nothing was written."
            exit 1
        fi
        say ""
    fi

    # ---- 1. Download -----------------------------------------------------

    trap cleanup EXIT
    trap 'exit 130' INT
    trap 'exit 143' HUP TERM
    TMP_DIR="$(mktemp -d "${TMPDIR:-/tmp}/writfold-install.XXXXXX")" \
        || die "could not create a temporary directory"

    say "[1/4] Downloading into $TMP_DIR"
    download_asset "$ASSET"
    if [ "$agent" = yes ]; then
        download_asset "$AGENT_ASSET"
    fi
    if [ "$crawl" = yes ]; then
        download_asset "$CRAWL_ASSET"
    fi

    # ---- 2. Verify -------------------------------------------------------

    if [ "$several" = yes ]; then
        say "[2/4] Verifying SHA-256 of every binary before anything is installed"
        detail "$BIN:"
    else
        say "[2/4] Verifying SHA-256 before anything is installed"
    fi
    verify_asset "the binary" "$ASSET" "$pinned_sha"
    actual="$VERIFIED"
    if [ "$agent" = yes ]; then
        detail "$AGENT_BIN:"
        verify_asset "the $AGENT_BIN binary" "$AGENT_ASSET" "$pinned_agent_sha"
        agent_actual="$VERIFIED"
    fi
    if [ "$crawl" = yes ]; then
        detail "$CRAWL_BIN:"
        verify_asset "the $CRAWL_BIN binary" "$CRAWL_ASSET" "$pinned_crawl_sha"
        crawl_actual="$VERIFIED"
    fi

    # ---- 3. Install ------------------------------------------------------

    # Everything is staged and run before anything is renamed into place.
    if [ "$several" = yes ]; then
        say "[3/4] Installing $dest and the extra binaries you asked for"
    else
        say "[3/4] Installing $dest"
    fi
    stage_asset "binary" "$ASSET" "$dest" "$actual"
    bin_staged="$STAGE_PATH"
    new_version="$STAGE_VERSION"
    if [ "$agent" = yes ]; then
        stage_asset "$AGENT_BIN binary" "$AGENT_ASSET" "$agent_dest" "$agent_actual"
        agent_staged="$STAGE_PATH"
        new_agent_version="$STAGE_VERSION"
    fi
    if [ "$crawl" = yes ]; then
        stage_asset "$CRAWL_BIN binary" "$CRAWL_ASSET" "$crawl_dest" "$crawl_actual"
        crawl_staged="$STAGE_PATH"
        new_crawl_version="$STAGE_VERSION"
    fi
    place_asset "$bin_staged" "$dest"
    report_change "$old_version" "$new_version" "$dest"
    if [ "$agent" = yes ]; then
        place_asset "$agent_staged" "$agent_dest"
        report_change "$old_agent_version" "$new_agent_version" "$agent_dest"
    fi
    if [ "$crawl" = yes ]; then
        place_asset "$crawl_staged" "$crawl_dest"
        report_change "$old_crawl_version" "$new_crawl_version" "$crawl_dest"
    fi

    # ---- 4. Claude Code plugin -------------------------------------------

    say "[4/4] Claude Code plugin"
    plugin_failed=no
    if [ "$plugin_action" = ask ]; then
        detail "This would run, with $claude_path:"
        print_plugin_commands
        detail "Claude Code then writes its marketplace and plugin records under $claude_dir ($claude_from)."
        if ask "      Run these two commands now? [y/N]" n; then
            plugin_action=run
        else
            plugin_action=skip; plugin_why="you answered no"
        fi
    fi
    if [ "$plugin_action" = run ]; then
        detail "running: $MARKETPLACE_CMD"
        detail "(Claude Code writes under $claude_dir)"
        # Both arguments are fixed strings; nothing downloaded is passed on.
        if ! claude plugin marketplace add writfold-dev/writfold </dev/null; then
            warn "that command failed (it can, when the marketplace was added before); trying the next one anyway"
        fi
        detail "running: $PLUGIN_CMD"
        if claude plugin install writfold@writfold </dev/null; then
            detail "plugin step finished"
        else
            plugin_failed=yes
            warn "the plugin was not installed. The binary is installed; run these yourself to see the error:"
            print_plugin_commands >&2
        fi
    else
        detail "skipped, because $plugin_why."
        detail "Nothing was written under $claude_dir. To add the plugin later, run:"
        print_plugin_commands
        if [ "$plugin" = ask ] && [ -n "$claude_path" ] && [ "$plugin_why" != "you answered no" ]; then
            detail "or re-run this installer with --plugin:"
            detail "curl -fsSL https://writfold.dev/install.sh | sh -s -- --plugin"
        fi
    fi

    # ---- Summary ---------------------------------------------------------

    say ""
    say "Done. $new_version is at $dest"
    if [ "$agent" = yes ]; then
        say "      $new_agent_version is at $agent_dest"
    fi
    if [ "$crawl" = yes ]; then
        say "      $new_crawl_version is at $crawl_dest"
    fi
    case ":${PATH:-}:" in
        *":$install_dir:"*)
            on_path="$(command -v "$BIN" 2>/dev/null || true)"
            if [ -n "$on_path" ] && [ "$on_path" != "$dest" ]; then
                say "Note: another $BIN comes first on your PATH: $on_path"
            fi
            ;;
        *)
            say "Note: $install_dir is not on your PATH, and this installer does not edit"
            say "shell startup files. To use it in this shell:"
            say "    export PATH=\"$install_dir:\$PATH\""
            say "Add that line to your shell's startup file yourself to keep it"
            say "(fish: fish_add_path $install_dir)."
            ;;
    esac
    if [ "$agent" = yes ]; then
        say ""
        say "To start the harness, run: $AGENT_BIN --help"
        say "Inside it, /login signs in to OpenAI (or set OPENAI_API_KEY before starting it)."
    else
        say ""
        say "To also install the $AGENT_BIN harness, re-run with --agent:"
        say "    curl -fsSL https://writfold.dev/install.sh | sh -s -- --agent"
    fi
    if [ "$plugin_failed" = yes ]; then
        exit 1
    fi
}

{ main "$@"; }
