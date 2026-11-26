#!/usr/bin/env python3
"""Run the governed Midwest24 Core Systems Cloudflare deployment."""
from pathlib import Path
import subprocess
import sys

ATTRIBUTES = ("service", "midwest24-core", "credential", "cloudflare-access-automation")
ROOT = Path(__file__).resolve().parents[2]
CONFIGURE = ROOT / "scripts" / "system" / "configure_cloudflare_systems.py"

result = subprocess.run(
    ["secret-tool", "lookup", *ATTRIBUTES],
    stdin=subprocess.DEVNULL,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    check=False,
)
token = result.stdout.strip()
if result.returncode or not token:
    raise SystemExit("The approved Midwest24 Core Cloudflare credential is unavailable.")

completed = subprocess.run([sys.executable, str(CONFIGURE)], input=token + b"\n", cwd=ROOT)
raise SystemExit(completed.returncode)
