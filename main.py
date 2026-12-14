#!/usr/bin/env python3
"""Emit the alarm clock's own excuse as a single line for make.fun."""

import os
from pathlib import Path

LINE = (
    "I did ring — you slapped me three times, mumbled 'five more minutes,' "
    "and I legally became your accomplice, not your alarm."
)
LIMIT = 200


def check(payload):
    """Reject anything that is not one short line with one final newline."""
    if not 2 <= len(payload) <= LIMIT:
        raise ValueError(f"need 2-{LIMIT} chars incl. newline, got {len(payload)}")
    if not payload.endswith("\n") or payload.endswith("\n\n"):
        raise ValueError("exactly one trailing newline required")
    body = payload[:-1]
    if "\n" in body or "\r" in body:
        raise ValueError("entry must stay on one line")
    if not body.strip():
        raise ValueError("entry must not be blank")
    if body != body.strip() or "\t" in body:
        raise ValueError("entry must not have padding or tabs")


def destination():
    """Honour $MAKEFUN_OUTPUT_DIR, then /output, then the working directory."""
    chosen = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if chosen:
        folder = Path(chosen)
        folder.mkdir(parents=True, exist_ok=True)
        return folder
    if Path("/output").is_dir():
        return Path("/output")
    return Path.cwd()


def main():
    payload = LINE + "\n"
    check(payload)
    target = destination() / "entry.txt"
    target.write_bytes(payload.encode("utf-8"))
    # Verify the exact bytes on disk, not just that the write returned.
    on_disk = target.read_bytes()
    if on_disk != payload.encode("utf-8"):
        raise RuntimeError(f"read-back mismatch: {target}")
    check(on_disk.decode("utf-8"))
    print(LINE)


if __name__ == "__main__":
    main()
