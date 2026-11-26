#!/usr/bin/env python3
"""Run a TrueNAS hostname migration phase with the saved scoped credential."""
from pathlib import Path
import subprocess
import sys

ATTRIBUTES = ("service", "midwest24-core", "credential", "cloudflare-access-automation")
ROOT = Path(__file__).resolve().parents[2]
MIGRATE = ROOT / "scripts" / "system" / "migrate_truenas_admin_hostname.py"

if len(sys.argv) < 2:
    raise SystemExit("usage: run_truenas_admin_hostname_migration.py PHASE [OPTIONS]")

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

completed = subprocess.run(
    [sys.executable, str(MIGRATE), *sys.argv[1:]],
    input=token + b"\n",
    cwd=ROOT,
)
raise SystemExit(completed.returncode)
