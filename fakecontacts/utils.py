"""Small helpers shared across modules."""
from __future__ import annotations

import logging
import random
import secrets
import signal
import sys
import threading
from collections.abc import Callable

from .constants import APP, LOG_FORMAT, VERSION

_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")


def ascii_digits(text: str) -> str:
    return (text or "").translate(_DIGITS)


def banner() -> None:
    print("=" * 58)
    print(f"  {APP} v{VERSION} - fake contact generator")
    print("  CLI | web app | Telegram bot  -  files only")
    print("=" * 58)


def make_rng(seed: int | None = None) -> random.Random:
    if seed is None:
        seed = secrets.SystemRandom().getrandbits(128)
    return random.Random(seed)


def setup_logging(level: int = logging.INFO, quiet: bool = False) -> None:
    root = logging.getLogger()
    if root.handlers:
        return
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(logging.Formatter(LOG_FORMAT))
    root.addHandler(handler)
    root.setLevel(logging.WARNING if quiet else level)


def install_signal_handlers(on_signal: Callable[[str], None]) -> threading.Event:
    stop = threading.Event()

    def handle(signum: int, _frame: object) -> None:
        on_signal(signal.Signals(signum).name)
        stop.set()

    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            signal.signal(sig, handle)
        except (ValueError, OSError):
            pass
    return stop
