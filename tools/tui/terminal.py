"""TTY detection, guarded POSIX termios raw key reading, and NO_COLOR-aware ANSI styling."""

from __future__ import annotations

import os
import select
import sys
from typing import TextIO

try:
    import termios
    import tty

    HAS_TERMIOS = True
except ImportError:  # pragma: no cover - non-POSIX platforms
    termios = None  # type: ignore[assignment]
    tty = None  # type: ignore[assignment]
    HAS_TERMIOS = False

_ANSI_CODES = {
    "reset": "\033[0m",
    "bold": "\033[1m",
    "dim": "\033[2m",
    "red": "\033[31m",
    "green": "\033[32m",
    "yellow": "\033[33m",
    "blue": "\033[34m",
    "cyan": "\033[36m",
}


def supports_tty_raw_mode(
    stdin: TextIO | None = None,
    stdout: TextIO | None = None,
) -> bool:
    """Return True if raw-mode keypress UI is supported on the given streams."""
    in_stream = sys.stdin if stdin is None else stdin
    out_stream = sys.stdout if stdout is None else stdout
    if not HAS_TERMIOS:
        return False
    try:
        return bool(in_stream.isatty() and out_stream.isatty())
    except (AttributeError, ValueError, OSError):
        return False


def supports_color(stdout: TextIO | None = None) -> bool:
    """Return True if ANSI color codes should be emitted."""
    if os.environ.get("NO_COLOR"):
        return False
    out_stream = sys.stdout if stdout is None else stdout
    try:
        return bool(out_stream.isatty())
    except (AttributeError, ValueError, OSError):
        return False


def style(text: str, *styles: str, enabled: bool = True) -> str:
    """Wrap text in ANSI style sequences when enabled."""
    if not enabled or not styles:
        return text
    prefix = "".join(_ANSI_CODES.get(name, "") for name in styles)
    if not prefix:
        return text
    return f"{prefix}{text}{_ANSI_CODES['reset']}"


def read_raw_key(stdin: TextIO | None = None) -> str:
    """Read a single logical keypress using POSIX termios raw mode.

    Returns logical names: 'UP', 'DOWN', 'SPACE', 'ENTER', 'ESC', 'EOF', or single char.
    """
    if not HAS_TERMIOS or termios is None or tty is None:
        raise RuntimeError("termios raw mode is unavailable on this platform")

    in_stream = sys.stdin if stdin is None else stdin
    fd = in_stream.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        raw = os.read(fd, 1)
        if not raw:
            return "EOF"
        ch = raw.decode("utf-8", errors="replace")
        if ch == "\x03":
            raise KeyboardInterrupt
        if ch in ("\r", "\n"):
            return "ENTER"
        if ch == " ":
            return "SPACE"
        if ch == "\x1b":
            ready, _, _ = select.select([fd], [], [], 0.05)
            if not ready:
                return "ESC"
            raw_first = os.read(fd, 1)
            if not raw_first:
                return "EOF"
            seq_first = raw_first.decode("utf-8", errors="replace")
            if seq_first != "[":
                return "ESC"
            ready_next, _, _ = select.select([fd], [], [], 0.05)
            if not ready_next:
                return "ESC"
            raw_second = os.read(fd, 1)
            if not raw_second:
                return "EOF"
            seq_second = raw_second.decode("utf-8", errors="replace")
            if seq_second == "A":
                return "UP"
            if seq_second == "B":
                return "DOWN"
            return "ESC"
        return ch
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
