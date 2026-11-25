#!/usr/bin/env python3
"""Align the existing hosted-manual Access application product name.

Read the approved Access-scoped Cloudflare token from standard input. The
script refuses policy or application drift and changes only the application
name from the historical label to Midwest24 Core Manual.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import urllib.error
import urllib.request


ACCOUNT = "7b1608245aa5b61408b252c29b62a9e7"
APPLICATION = "12b4d5db-9161-404e-8367-8683c50a03c5"
IDP = "cb7848e5-636c-4465-9815-72a89e646594"
DOMAIN = "manual.midwest24.com"
OLD_NAME = "Midwest24 Staff Manual"
NAME = "Midwest24 Core Manual"
OWNER = "jesse@midwest24.com"


token = sys.stdin.read().strip()
if not token:
    raise SystemExit("A Cloudflare Access token is required on standard input.")


def api(method: str, path: str, data=None):
    request = urllib.request.Request(
        f"https://api.cloudflare.com/client/v4/accounts/{ACCOUNT}{path}",
        method=method,
        data=None if data is None else json.dumps(data).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = json.load(response)
    except urllib.error.HTTPError as exc:
        raise RuntimeError(
            f"{method} {path}: HTTP {exc.code}: {exc.read().decode()[:500]}"
        ) from None
    if not payload.get("success"):
        raise RuntimeError(f"{method} {path}: {payload.get('errors')}")
    return payload["result"]


app_path = f"/access/apps/{APPLICATION}"
policy_path = f"{app_path}/policies"
before = api("GET", app_path)
policies_before = api("GET", policy_path)

expected_application = {
    "id": APPLICATION,
    "domain": DOMAIN,
    "type": "self_hosted",
    "session_duration": "24h",
    "allowed_idps": [IDP],
    "auto_redirect_to_identity": True,
    "allow_authenticate_via_warp": False,
    "app_launcher_visible": True,
}
actual_application = {key: before.get(key) for key in expected_application}
if actual_application != expected_application:
    raise RuntimeError(f"Manual Access application drifted: {actual_application}")
if before.get("name") not in {OLD_NAME, NAME}:
    raise RuntimeError(f"Unexpected Manual Access application name: {before.get('name')!r}")

if len(policies_before) != 1:
    raise RuntimeError(f"Expected one Manual Access policy; found {len(policies_before)}")
policy = policies_before[0]
expected_policy = {
    "name": "Midwest24 — Jesse Admin",
    "decision": "allow",
    "precedence": 1,
    "include": [{"email": {"email": OWNER}}],
    "require": [],
    "exclude": [],
}
actual_policy = {key: policy.get(key) for key in expected_policy}
if actual_policy != expected_policy:
    raise RuntimeError(f"Manual Access policy drifted: {actual_policy}")

stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
backup_path = Path(f"/tmp/m24-manual-access-before-{stamp}.json")
backup_path.write_text(json.dumps({
    "application": before,
    "policies": policies_before,
}, indent=2, sort_keys=True) + "\n")
backup_path.chmod(0o600)

changed = before.get("name") != NAME
if changed:
    api("PUT", app_path, {
        "name": NAME,
        "type": "self_hosted",
        "domain": DOMAIN,
        "session_duration": "24h",
        "allowed_idps": [IDP],
        "auto_redirect_to_identity": True,
        "allow_authenticate_via_warp": False,
        "app_launcher_visible": True,
    })

after = api("GET", app_path)
policies_after = api("GET", policy_path)
if after.get("name") != NAME:
    raise RuntimeError(f"Manual Access application name did not save: {after.get('name')!r}")
after_application = {key: after.get(key) for key in expected_application}
if after_application != expected_application:
    raise RuntimeError(f"Manual Access application changed unexpectedly: {after_application}")
if [{key: item.get(key) for key in expected_policy} for item in policies_after] != [expected_policy]:
    raise RuntimeError("Manual Access policy changed unexpectedly during the name update.")

print(json.dumps({
    "application_id": APPLICATION,
    "name": after["name"],
    "domain": after["domain"],
    "changed": changed,
    "authorized_email": OWNER,
    "identity_provider": IDP,
    "backup": str(backup_path),
    "verification": "PASS",
}, indent=2, sort_keys=True))
