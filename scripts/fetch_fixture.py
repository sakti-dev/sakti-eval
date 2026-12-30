#!/usr/bin/env python3
"""Shallow-fetch a Multi-SWE-bench fixture repository at its pinned base_commit.

Usage:
    python3 scripts/fetch_fixture.py fixtures/multi-swe-bench/vuejs__core-11694.json
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: fetch_fixture.py <fixture.json>", file=sys.stderr)
        return 2
    fixture_path = Path(sys.argv[1])
    data = json.loads(fixture_path.read_text(encoding="utf-8"))
    tid = data["id"]
    repo = data["repo"]
    base_commit = data["base_commit"]
    dest = Path(".fixtures-cache") / tid

    if (dest / ".git").is_dir():
        head = subprocess.check_output(
            ["git", "-C", str(dest), "rev-parse", "HEAD"], text=True
        ).strip()
        if head == base_commit:
            print(f"already ready: {dest} @ {base_commit[:12]}")
            return 0

    dest.mkdir(parents=True, exist_ok=True)
    if not (dest / ".git").is_dir():
        subprocess.run(["git", "init", "-q", str(dest)], check=True)
        subprocess.run(
            ["git", "-C", str(dest), "remote", "add", "origin", repo], check=True
        )
    subprocess.run(
        ["git", "-C", str(dest), "fetch", "--depth", "1", "origin", base_commit],
        check=True,
    )
    subprocess.run(
        ["git", "-C", str(dest), "checkout", "--detach", "FETCH_HEAD"], check=True
    )
    print(f"ready: {dest} @ {base_commit[:12]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
