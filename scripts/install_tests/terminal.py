#!/usr/bin/env python3
"""What install.sh's tests need of a terminal. Standard library only.

    terminal.py run COLS OUT [--send TEXT --after PATTERN] -- CMD...
        run CMD on a pseudo-terminal COLS wide; its bytes go to OUT; TEXT is
        typed once PATTERN has been printed. Exits with CMD's status.
    terminal.py show FILE
        FILE as a terminal would show it: no colour, rewritten rows rewritten.
    terminal.py widest FILE
        the width of the longest shown row without a word of 40 cells or more.
"""
import fcntl
import os
import pty
import re
import select
import signal
import struct
import sys
import termios
import time


def run(cols, out, send, after, command):
    pid, fd = pty.fork()
    if pid == 0:
        fcntl.ioctl(0, termios.TIOCSWINSZ, struct.pack("HHHH", 50, cols, 0, 0))
        os.execvp(command[0], command)
    seen, sent, deadline = b"", False, time.monotonic() + 30
    while time.monotonic() < deadline:
        if select.select([fd], [], [], 0.2)[0]:
            try:
                chunk = os.read(fd, 65536)
            except OSError:
                break
            if not chunk:
                break
            seen += chunk
        if send is not None and not sent and after in seen:
            # A person types after the question is read; typed in the instant
            # between the prompt and dash's `read`, Ctrl+C can leave it waiting.
            time.sleep(0.2)
            os.write(fd, send)
            sent = True
    else:
        os.killpg(pid, signal.SIGKILL)
        seen += b"\n[terminal.py: timed out]\n"
    status = os.waitpid(pid, 0)[1]
    with open(out, "wb") as sink:
        sink.write(seen)
    return os.waitstatus_to_exitcode(status) % 256


def shown(path):
    with open(path, "rb") as source:
        text = source.read().decode("utf-8", "replace")
    text = re.sub(r"\x1b\[[0-9;]*m", "", text).replace("\r\n", "\n")
    rows = []
    for row in text.split("\n"):
        screen = ""
        for part in row.split("\r"):
            screen = part + screen[len(part):]
        rows.append(screen.rstrip())
    return "\n".join(rows)


def main():
    mode = sys.argv[1]
    if mode == "show":
        sys.stdout.write(shown(sys.argv[2]))
        return 0
    if mode == "widest":
        # A row holding a checksum, an address or a long path is never cut.
        rows = [r for r in shown(sys.argv[2]).split("\n") if all(len(w) < 40 for w in r.split())]
        print(max((len(r) for r in rows), default=0))
        return 0
    cols, out, rest = int(sys.argv[2]), sys.argv[3], sys.argv[4:]
    split = rest.index("--")
    options, command = rest[:split], rest[split + 1:]
    send = after = None
    if options:
        send = options[options.index("--send") + 1].encode().decode("unicode_escape").encode("latin-1")
        after = options[options.index("--after") + 1].encode()
    return run(cols, out, send, after, command)


if __name__ == "__main__":
    sys.exit(main())
