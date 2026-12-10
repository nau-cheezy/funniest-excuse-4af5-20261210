#!/usr/bin/env python3
"""Write the one-line excuse for being late to /output/entry.txt.

Reads entry.txt next to this script, validates it (exactly one line,
1-200 characters, pure ASCII, no trailing newline), then writes it
byte-for-byte to $MAKEFUN_OUTPUT_DIR/entry.txt (default /output)
with no trailing newline, mode 0644, and re-reads the output to
verify its bytes and sha256 match what was written.
"""

import hashlib
import os
import sys
from pathlib import Path

ENTRY = "Sorry I'm late, but a goose blocked my driveway and I wasn't dressed for a knife fight."


def main() -> int:
    here = Path(__file__).resolve().parent
    src = here / "entry.txt"
    try:
        raw = src.read_bytes()
    except OSError as exc:
        print(f"error: cannot read {src}: {exc}", file=sys.stderr)
        return 1

    if raw.endswith(b"\n"):
        print("error: entry.txt must not end with a newline", file=sys.stderr)
        return 1
    if b"\r" in raw:
        print("error: entry.txt must not contain carriage returns", file=sys.stderr)
        return 1

    try:
        text = raw.decode("ascii")
    except UnicodeDecodeError:
        print("error: entry.txt must be pure ASCII", file=sys.stderr)
        return 1

    if raw != ENTRY.encode("ascii"):
        print("error: entry.txt does not match the expected line", file=sys.stderr)
        return 1

    lines = text.split("\n")
    if len(lines) != 1 or not lines[0]:
        print("error: entry must be exactly one non-empty line", file=sys.stderr)
        return 1
    if not (1 <= len(lines[0]) <= 200):
        print(f"error: entry is {len(lines[0])} chars, must be 1-200", file=sys.stderr)
        return 1

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.txt"
    out_path.write_bytes(raw)
    os.chmod(out_path, 0o644)

    # Verify the bytes actually on disk: read the file back and compare
    # byte-for-byte (and by size) against what was written, then confirm
    # the sha256 as well. Any mismatch means the write did not land
    # intact, so fail instead of reporting success.
    written = out_path.read_bytes()
    if written != raw:
        print("error: output bytes differ from entry.txt", file=sys.stderr)
        return 1
    if len(written) != len(raw):
        print("error: output size mismatch", file=sys.stderr)
        return 1
    digest = hashlib.sha256(written).hexdigest()
    expected = hashlib.sha256(raw).hexdigest()
    if digest != expected:
        print("error: output sha256 mismatch", file=sys.stderr)
        return 1

    print(f"wrote {out_path} ({len(lines[0])} chars, sha256 {digest})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
