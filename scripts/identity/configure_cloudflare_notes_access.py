#!/usr/bin/env python3
"""Create and verify the exact-host Cloudflare Access gate for Notes.

Read the scoped Cloudflare credential from standard input. The token is never
printed, written to disk, or accepted as a command argument.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import urllib.error
import urllib.request


ACCOUNT = "7b1608245aa5b61408b252c29b62a9e7"
IDP = "cb7848e5-636c-4465-9815-72a89e646594"
WILDCARD_APP = "bcbd22e1-df3f-4268-aa7d-6ab063a68e4d"
DOMAIN = "notes.midwest24.com"
NAME = "Midwest24 Core Notes"
EMAILS = [
    "jesse@midwest24.com",
    "sheilasb15@gmail.com",
    "arceusthegod27@gmail.com",
    "rayraptor27@gmail.com",
    "lucariothegod100@gmail.com",
]
POLICY_NAME = "Midwest24 Core Notes — approved users"

token = sys.stdin.read().strip()
if not token:
    raise SystemExit("A Cloudflare API token is required on standard input.")


def api(method, path, data=None):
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
        raise RuntimeError(f"{method} {path}: HTTP {exc.code}: {exc.read().decode()[:500]}") from None
    if not payload.get("success"):
        raise RuntimeError(f"{method} {path}: {payload.get('errors')}")
    return payload["result"]


idps = api("GET", "/access/identity_providers")
matching_idps = [item for item in idps if item.get("id") == IDP]
if len(matching_idps) != 1 or matching_idps[0].get("type") != "oidc":
    raise RuntimeError("The governed Midwest24 Core Identity provider is missing or not OIDC.")

apps = api("GET", "/access/apps?per_page=100")
wildcards = [app for app in apps if app.get("id") == WILDCARD_APP and app.get("domain") == "*.midwest24.com"]
if len(wildcards) != 1:
    raise RuntimeError("The governed wildcard protection application has drifted.")
matches = [app for app in apps if app.get("domain") == DOMAIN]
if len(matches) > 1:
    raise RuntimeError(f"Multiple Access applications protect {DOMAIN}; refusing mutation.")

stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
backup_path = Path(f"/tmp/m24-notes-access-before-{stamp}.json")
backup_path.write_text(json.dumps({
    "wildcard_application": api("GET", f"/access/apps/{WILDCARD_APP}"),
    "wildcard_policies": api("GET", f"/access/apps/{WILDCARD_APP}/policies"),
    "exact_application": None if not matches else api("GET", f"/access/apps/{matches[0]['id']}"),
    "exact_policies": [] if not matches else api("GET", f"/access/apps/{matches[0]['id']}/policies"),
}, indent=2, sort_keys=True) + "\n")
backup_path.chmod(0o600)

expected_include = [{"email": {"email": email}} for email in EMAILS]
expected_require = [{"login_method": {"id": IDP}}]
if not matches:
    app = api("POST", "/access/apps", {
        "name": NAME,
        "type": "self_hosted",
        "domain": DOMAIN,
        "session_duration": "24h",
        "allowed_idps": [IDP],
        "auto_redirect_to_identity": True,
        "allow_authenticate_via_warp": False,
        "app_launcher_visible": False,
        "policies": [{
            "name": POLICY_NAME,
            "decision": "allow",
            "precedence": 1,
            "include": expected_include,
            "require": expected_require,
            "exclude": [],
            "session_duration": "24h",
        }],
    })
    created = True
else:
    app = api("GET", f"/access/apps/{matches[0]['id']}")
    created = False

app = api("GET", f"/access/apps/{app['id']}")
policies = api("GET", f"/access/apps/{app['id']}/policies")
app_expected = {
    "name": NAME,
    "domain": DOMAIN,
    "type": "self_hosted",
    "session_duration": "24h",
    "allowed_idps": [IDP],
    "auto_redirect_to_identity": True,
    "app_launcher_visible": False,
}
app_actual = {key: app.get(key) for key in app_expected}
if app_actual != app_expected:
    raise RuntimeError(f"Exact Notes application differs from reviewed configuration: {app_actual}")
if len(policies) != 1:
    raise RuntimeError(f"Expected one exact Notes policy; found {len(policies)}")
policy = policies[0]
policy_expected = {
    "name": POLICY_NAME,
    "decision": "allow",
    "precedence": 1,
    "include": expected_include,
    "require": expected_require,
    "exclude": [],
    "session_duration": "24h",
}
policy_actual = {key: policy.get(key) for key in policy_expected}
if policy_actual != policy_expected:
    raise RuntimeError(f"Exact Notes policy differs from reviewed configuration: {policy_actual}")

print(json.dumps({
    "application_id": app["id"],
    "application_aud": app["aud"],
    "policy_id": policy["id"],
    "domain": app["domain"],
    "created": created,
    "allowed_idps": app["allowed_idps"],
    "authorized_emails": EMAILS,
    "backup": str(backup_path),
    "wildcard_preserved": WILDCARD_APP,
    "verification": "PASS",
}, indent=2, sort_keys=True))
