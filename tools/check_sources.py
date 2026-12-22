#!/usr/bin/env python3
"""Offline sanity check for the source register.

Network checks are opt-in because many issuer sites block datacenter clients and
a timeout is not proof that a source is dead.  The pinned GitHub files can be
checked separately with ``--github`` using the authenticated ``gh`` CLI.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "spec" / "sources.json"
PIN_RE = re.compile(r"https://github\.com/([^/]+/[^/]+)/blob/([0-9a-f]{40})/(.+?)(?:#.*)?$")


def load() -> dict[str, list[str]]:
    data = json.loads(SOURCES.read_text())
    if not isinstance(data, dict) or not data:
        raise SystemExit("empty source register")
    for sid, entry in data.items():
        if (
            not re.fullmatch(r"[A-Z]{1,4}\d{1,3}", sid)
            or not isinstance(entry, list)
            or len(entry) != 2
            or not all(isinstance(x, str) and x for x in entry)
            or not entry[1].startswith(("http://", "https://"))
        ):
            raise SystemExit(f"bad source entry: {sid}")
    return data


def github_pinned(sources: dict[str, list[str]]) -> list[tuple[str, str, str, str]]:
    out = []
    for sid, (_, url) in sources.items():
        match = PIN_RE.match(url)
        if not match:
            continue
        repo, sha, path = match.groups()
        out.append((sid, repo, sha, path))
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--github", action="store_true", help="check pinned files with gh api")
    args = parser.parse_args()
    sources = load()
    pinned = github_pinned(sources)
    branch_pinned = [sid for sid, (_, url) in sources.items() if "/blob/" in url and sid not in {p[0] for p in pinned}]
    print(f"sources: {len(sources)}")
    print(f"unique URLs: {len({entry[1] for entry in sources.values()})}")
    print(f"exact commit pins: {len(pinned)}")
    print(f"branch/other pins: {len(branch_pinned)} ({', '.join(branch_pinned)})")
    if not args.github:
        print("offline checks: OK (use --github for pinned-file existence)")
        return 0
    failures = 0
    for sid, repo, sha, path in pinned:
        proc = subprocess.run(
            ["gh", "api", f"repos/{repo}/contents/{path}?ref={sha}", "--jq", ".size"],
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0:
            failures += 1
            print(f"FAIL {sid} {repo} {path}: {proc.stderr.strip()[:160]}")
    print(f"pinned GitHub checks: {len(pinned) - failures}/{len(pinned)} resolved")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
