#!/usr/bin/env python3
"""Compatibility launcher for `python fakecontacts.py`."""
from fakecontacts.cli import main

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        print("\nBye.")
