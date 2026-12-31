"""Allow running as `python -m osfi_licat`."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
