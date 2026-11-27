#!/usr/bin/env python3
"""Publish and verify the persistent Diagrams Library path.

The scoped Cloudflare credential is read from standard input and is never
printed, written to disk, or accepted as a command-line argument.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import urllib.error
import urllib.request

ACCOUNT = "7b1608245aa5b61408b252c29b62a9e7"
TUNNEL = "04104db5-d375-4fc3-8ac6-7d57e63e46a9"
ACCESS_APP = "5a5cd72c-18d4-4f3e-8c5d-947e4811ca8e"
HOST = "diagrams.midwest24.com"
EDITOR_ORIGIN = "http://192.168.86.150:30090"
LIBRARY_ORIGIN = "http://192.168.86.150:30091"
OWNER_POLICY = "44f4d3b8-3c4d-4afc-8698-f02a0aa7b4c3"

token = sys.stdin.read().strip()
if not token:
    raise SystemExit("The approved Cloudflare credential is required on standard input.")


def api(method, path, data=None):
    request = urllib.request.Request("https://api.cloudflare.com/client/v4" + path, method=method,
        data=None if data is None else json.dumps(data).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response: payload = json.load(response)
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"{method} {path}: HTTP {exc.code}: {exc.read().decode(errors='replace')[:700]}") from None
    if not payload.get("success"): raise RuntimeError(f"{method} {path}: {payload.get('errors')}")
    return payload["result"]


app = api("GET", f"/accounts/{ACCOUNT}/access/apps/{ACCESS_APP}")
policy_ids = {p if isinstance(p, str) else p.get("id") for p in app.get("policies", [])}
if app.get("domain") != HOST or policy_ids != {OWNER_POLICY}:
    raise RuntimeError("The exact-host Diagrams Access application or owner policy has drifted.")

path = f"/accounts/{ACCOUNT}/cfd_tunnel/{TUNNEL}/configurations"
tunnel = api("GET", path)
config = tunnel.get("config") or {}
ingress = config.get("ingress") or []
if not ingress or ingress[-1].get("service") != "http_status:404":
    raise RuntimeError("Tunnel fallback is missing or is not last.")
defaults = [x for x in ingress if x.get("hostname") == HOST and not x.get("path")]
libraries = [x for x in ingress if x.get("hostname") == HOST and x.get("path")]
if len(defaults) != 1 or defaults[0].get("service") != EDITOR_ORIGIN:
    raise RuntimeError("The existing Draw.io route has drifted.")
if libraries: raise RuntimeError("Unexpected path-specific Diagrams tunnel routes exist.")

stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
backup = Path(f"/tmp/midwest24-diagrams-tunnel-before-{stamp}.json")
backup.write_text(json.dumps(tunnel, indent=2, sort_keys=True) + "\n"); backup.chmod(0o600)

default_index = ingress.index(defaults[0])
ingress[default_index] = {"hostname": HOST, "service": LIBRARY_ORIGIN}
api("PUT", path, {"config": {**config, "ingress": ingress}})

verified = api("GET", path)
routes = [x for x in (verified.get("config") or {}).get("ingress", []) if x.get("hostname") == HOST]
expected = [{"hostname": HOST, "service": LIBRARY_ORIGIN}]
if routes != expected: raise RuntimeError(f"Diagrams route verification failed: {routes}")
print(json.dumps({"hostname": HOST, "library_path": "/library/", "library_origin": LIBRARY_ORIGIN,
                  "editor_origin": EDITOR_ORIGIN, "access_application": ACCESS_APP,
                  "owner_policy": OWNER_POLICY, "backup": str(backup), "verification": "PASS"}, indent=2))
