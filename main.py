#!/usr/bin/env python3
"""Validator for the Friday-deploy one-liner.

The joke treats the incident channel as a social commitment: you did
not deploy before the weekend, you booked the weekend with the pager.
This program keeps the line inside the 140-character gate, checks the
setup and punchline survive in order, bans the stock deployment
phrases judges have read a thousand times, and writes the surviving
line to /output/entry.txt.
"""

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENTRY = HERE / "entry.txt"
OUT = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
CAP = 140
SETUP = "Deploying on a Friday"
PUNCHLINE = "weekend plans with the incident channel"
STOCK = ("never deploy", "read-only friday", "yolo", "works on my machine",
         "hotfix", "rollback friday", "see you monday")


def read_entry() -> str:
    raw = ENTRY.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        raise SystemExit("BOM detected; deploys start clean")
    if raw.endswith((b"\n", b"\r")):
        raise SystemExit("no trailing newline; the line ends at the full stop")
    return raw.decode("utf-8")


def audit(line: str) -> list[str]:
    problems = []
    if "\n" in line or "\r" in line:
        problems.append("one line only; a paragraph is a postmortem")
    if not 1 <= len(line) <= CAP:
        problems.append(f"{len(line)} chars, cap is {CAP}")
    if SETUP not in line:
        problems.append("the Friday deploy must be named up front")
    if PUNCHLINE not in line:
        problems.append("the incident-channel plans are the punchline")
    if SETUP in line and PUNCHLINE in line:
        if line.index(SETUP) > line.index(PUNCHLINE):
            problems.append("setup before punchline, like a deploy before the weekend")
    for stock in STOCK:
        if stock in line.lower():
            problems.append(f"stock phrase banned: {stock}")
    if not line.endswith("."):
        problems.append("end with a full stop, not a plea to the on-call")
    if line.count("Friday") != 1:
        problems.append("one Friday is quite enough for one weekend")
    if "incident channel" not in line:
        problems.append("someone has to host these weekend plans")
    if not 10 <= len(line.split()) <= 20:
        problems.append("short enough to land before the pager goes off")
    if "just making" not in line:
        problems.append("the understatement carries it: 'just making'")
    return problems


def main() -> int:
    line = read_entry()
    problems = audit(line)
    if problems:
        raise SystemExit("entry rejected: " + "; ".join(problems))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "entry.txt").write_text(line, encoding="utf-8")
    if (OUT / "entry.txt").read_bytes() != ENTRY.read_bytes():
        raise SystemExit("round-trip check failed: output bytes differ")
    print(f"OK: {len(line)} chars, weekend plans intact -> {OUT / 'entry.txt'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
