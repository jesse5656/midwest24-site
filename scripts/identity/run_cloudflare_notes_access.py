#!/usr/bin/env python3
"""Run the guarded Notes Access change with the approved OS credential."""
from __future__ import annotations

from pathlib import Path
import subprocess
import sys


ATTRIBUTES = (
    "service", "midwest24-core",
    "credential", "cloudflare-access-automation",
)
ROOT = Path(__file__).resolve().parents[2]
CONFIGURE = ROOT / "scripts" / "identity" / "configure_cloudflare_notes_access.py"


result = subprocess.run(
    ["secret-tool", "lookup", *ATTRIBUTES],
    stdin=subprocess.DEVNULL,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    check=False,
)
token = result.stdout.strip()
if result.returncode or not token:
    raise SystemExit(
        "The approved OS credential ‘Midwest24 Core Cloudflare Access Automation’ "
        "is unavailable. No Cloudflare request was made."
    )

completed = subprocess.run(
    [sys.executable, str(CONFIGURE)],
    input=token + b"\n",
    cwd=ROOT,
)
raise SystemExit(completed.returncode)
