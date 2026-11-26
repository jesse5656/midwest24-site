#!/usr/bin/env python3
"""Publish and verify the owner-only Midwest24 Core Systems route.

The scoped Cloudflare credential is read from standard input and is never
printed, written to disk, or accepted as a command-line argument.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import urllib.error
import urllib.parse
import urllib.request


ACCOUNT = "7b1608245aa5b61408b252c29b62a9e7"
TUNNEL = "04104db5-d375-4fc3-8ac6-7d57e63e46a9"
IDP = "cb7848e5-636c-4465-9815-72a89e646594"
ADMIN_POLICY = "44f4d3b8-3c4d-4afc-8698-f02a0aa7b4c3"
HOST = "systems.midwest24.com"
ORIGIN = "http://192.168.86.150:30258"
NAME = "Midwest24 Core Systems"
ICON = "https://midwest24.com/assets/branding/logos/midwest24-core-systems-icon.png"

token = sys.stdin.read().strip()
if not token:
    raise SystemExit("The approved Cloudflare credential is required on standard input.")


def api(method: str, path: str, data=None):
    request = urllib.request.Request(
        "https://api.cloudflare.com/client/v4" + path,
        method=method,
        data=None if data is None else json.dumps(data).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = json.load(response)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode(errors="replace")[:700]
        raise RuntimeError(f"{method} {path}: HTTP {exc.code}: {body}") from None
    if not payload.get("success"):
        raise RuntimeError(f"{method} {path}: {payload.get('errors')}")
    return payload.get("result")


apps = api("GET", f"/accounts/{ACCOUNT}/access/apps?per_page=100")
matches = [app for app in apps if app.get("domain") == HOST]
if len(matches) > 1:
    raise RuntimeError(f"Multiple Access applications protect {HOST}; refusing mutation.")

policies = api("GET", f"/accounts/{ACCOUNT}/access/policies?per_page=100")
admin = [policy for policy in policies if policy.get("id") == ADMIN_POLICY]
expected_include = [{"email": {"email": "jesse@midwest24.com"}}]
if len(admin) != 1 or admin[0].get("decision") != "allow" or admin[0].get("include") != expected_include:
    raise RuntimeError("The governed Jesse-only reusable Access policy has drifted.")

tunnel_path = f"/accounts/{ACCOUNT}/cfd_tunnel/{TUNNEL}/configurations"
tunnel = api("GET", tunnel_path)
ingress = (tunnel.get("config") or {}).get("ingress") or []
route_matches = [item for item in ingress if item.get("hostname") == HOST]
if len(route_matches) > 1:
    raise RuntimeError(f"Multiple tunnel routes publish {HOST}; refusing mutation.")
if route_matches and route_matches[0].get("service") != ORIGIN:
    raise RuntimeError(f"Existing {HOST} tunnel route points to an unexpected origin.")
if not ingress or ingress[-1].get("service") != "http_status:404":
    raise RuntimeError("Tunnel fallback is missing or not last; refusing to reorder routes.")

zones = api("GET", "/zones?" + urllib.parse.urlencode({"name": "midwest24.com"}))
if len(zones) != 1:
    raise RuntimeError("Expected exactly one Cloudflare zone for midwest24.com.")
zone_id = zones[0]["id"]
dns_path = f"/zones/{zone_id}/dns_records"
dns_matches = api("GET", dns_path + "?" + urllib.parse.urlencode({"name": HOST}))
if len(dns_matches) > 1:
    raise RuntimeError(f"Multiple DNS records exist for {HOST}; refusing mutation.")
dns_target = f"{TUNNEL}.cfargotunnel.com"
if dns_matches:
    record = dns_matches[0]
    if record.get("type") != "CNAME" or record.get("content") != dns_target or not record.get("proxied"):
        raise RuntimeError(f"Existing DNS record for {HOST} differs from the governed tunnel record.")

stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
backup_path = Path(f"/tmp/midwest24-core-systems-cloudflare-before-{stamp}.json")
backup_path.write_text(json.dumps({
    "access_application": matches[0] if matches else None,
    "tunnel_configuration": tunnel,
    "dns_record": dns_matches[0] if dns_matches else None,
}, indent=2, sort_keys=True) + "\n")
backup_path.chmod(0o600)

created_app = False
if not matches:
    app = api("POST", f"/accounts/{ACCOUNT}/access/apps", {
        "name": NAME,
        "type": "self_hosted",
        "domain": HOST,
        "destinations": [{"type": "public", "uri": HOST}],
        "session_duration": "8h",
        "allowed_idps": [IDP],
        "auto_redirect_to_identity": True,
        "allow_authenticate_via_warp": False,
        "app_launcher_visible": True,
        "app_launcher_logo_url": ICON,
        "policies": [{"id": ADMIN_POLICY, "precedence": 1}],
        "custom_deny_message": "Midwest24 Core Systems is restricted to the system administrator.",
    })
    created_app = True
else:
    app = matches[0]

created_dns = False
if not dns_matches:
    api("POST", dns_path, {
        "type": "CNAME",
        "name": HOST,
        "content": dns_target,
        "proxied": True,
        "ttl": 1,
        "comment": "Midwest24 Core Systems owner-only Cloudflare Tunnel route",
    })
    created_dns = True

created_route = False
if not route_matches:
    updated_ingress = [*ingress[:-1], {"hostname": HOST, "service": ORIGIN}, ingress[-1]]
    api("PUT", tunnel_path, {"config": {
        **(tunnel.get("config") or {}),
        "ingress": updated_ingress,
    }})
    created_route = True

# Verify the exact persisted resources and their protective linkage.
verified_app = api("GET", f"/accounts/{ACCOUNT}/access/apps/{app['id']}")
verified_tunnel = api("GET", tunnel_path)
verified_dns = api("GET", dns_path + "?" + urllib.parse.urlencode({"name": HOST}))
verified_routes = [
    item for item in (verified_tunnel.get("config") or {}).get("ingress", [])
    if item.get("hostname") == HOST and item.get("service") == ORIGIN
]
linked_policies = verified_app.get("policies") or []
linked_ids = {item if isinstance(item, str) else item.get("id") for item in linked_policies}
if verified_app.get("name") != NAME or verified_app.get("domain") != HOST:
    raise RuntimeError("Access application verification failed.")
if ADMIN_POLICY not in linked_ids:
    raise RuntimeError("The Jesse-only reusable Access policy is not attached.")
if len(verified_routes) != 1:
    raise RuntimeError("Tunnel route verification failed.")
if len(verified_dns) != 1 or not verified_dns[0].get("proxied") or verified_dns[0].get("content") != dns_target:
    raise RuntimeError("DNS route verification failed.")

print(json.dumps({
    "application_id": verified_app["id"],
    "application_name": verified_app["name"],
    "hostname": HOST,
    "origin": ORIGIN,
    "owner_policy": ADMIN_POLICY,
    "created": {"access_application": created_app, "dns": created_dns, "tunnel_route": created_route},
    "backup": str(backup_path),
    "verification": "PASS",
}, indent=2, sort_keys=True))
