"""Run FakeContacts with `python -m fakecontacts`."""
from .cli import main

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        print("\nBye.")
