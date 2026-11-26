#!/usr/bin/env python3
"""Move the governed TrueNAS administration route to admin.midwest24.com.

The scoped Cloudflare credential is read from standard input. Run create,
secure, and retire as separate phases so the replacement can be tested before
the legacy origin path is removed.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import ipaddress
from pathlib import Path
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

ACCOUNT = "7b1608245aa5b61408b252c29b62a9e7"
TUNNEL = "04104db5-d375-4fc3-8ac6-7d57e63e46a9"
ZONE = "midwest24.com"
OLD_HOST = "admin.midwestguard.net"
NEW_HOST = "admin.midwest24.com"
OLD_APP = "1f1d51b0-0df5-4e25-88cd-6d05d5a94cb9"
PC_BYPASS = "e2dd0412-76e1-46dc-ae22-0a471f1942e6"
ADMIN_ALLOW = "2c279b9f-21cd-4f21-9497-f1401958b9ff"
ORIGIN = "https://192.168.86.150:443"
TUNNEL_TARGET = f"{TUNNEL}.cfargotunnel.com"

parser = argparse.ArgumentParser()
parser.add_argument("phase", choices=("audit", "create", "refresh-bypass", "secure", "retire"))
parser.add_argument("--origin-server-name")
parser.add_argument("--preserve-origin-tls-exception", action="store_true")
args = parser.parse_args()

token = sys.stdin.read().strip()
if not token:
    raise SystemExit("The approved Cloudflare credential is required on standard input.")


def api(method: str, path: str, data=None):
    req = urllib.request.Request(
        "https://api.cloudflare.com/client/v4" + path,
        method=method,
        data=None if data is None else json.dumps(data).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            payload = json.load(response)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode(errors="replace")[:700]
        raise RuntimeError(f"{method} {path}: HTTP {exc.code}: {body}") from None
    if not payload.get("success"):
        raise RuntimeError(f"{method} {path}: {payload.get('errors')}")
    return payload.get("result")


def linked_policy_ids(app):
    return {
        item if isinstance(item, str) else item.get("id")
        for item in (app.get("policies") or [])
    }


apps = api("GET", f"/accounts/{ACCOUNT}/access/apps?per_page=200")
old_matches = [app for app in apps if app.get("id") == OLD_APP or app.get("domain") == OLD_HOST]
if len(old_matches) > 1:
    raise RuntimeError("Multiple legacy TrueNAS Access applications exist.")
old = old_matches[0] if old_matches else None
if old and (old.get("domain") != OLD_HOST or old.get("type") != "self_hosted"):
    raise RuntimeError("The governed legacy TrueNAS Access application has drifted.")
if old and linked_policy_ids(old) != {PC_BYPASS, ADMIN_ALLOW}:
    raise RuntimeError("The legacy TrueNAS policy linkage has drifted.")

policies = api("GET", f"/accounts/{ACCOUNT}/access/policies?per_page=200")
by_id = {item.get("id"): item for item in policies}
if by_id.get(PC_BYPASS, {}).get("decision") != "bypass":
    raise RuntimeError("The governed workstation bypass policy has drifted.")
if by_id.get(ADMIN_ALLOW, {}).get("decision") != "allow":
    raise RuntimeError("The governed administrator allow policy has drifted.")

new_matches = [app for app in apps if app.get("domain") == NEW_HOST]
if len(new_matches) > 1:
    raise RuntimeError("Multiple Access applications protect the replacement hostname.")

tunnel_path = f"/accounts/{ACCOUNT}/cfd_tunnel/{TUNNEL}/configurations"
tunnel = api("GET", tunnel_path)
config = tunnel.get("config") or {}
ingress = config.get("ingress") or []
if not ingress or ingress[-1].get("service") != "http_status:404":
    raise RuntimeError("Tunnel catch-all is missing or is not the final rule.")
old_routes = [r for r in ingress if r.get("hostname") == OLD_HOST]
new_routes = [r for r in ingress if r.get("hostname") == NEW_HOST]
if len(old_routes) > 1 or len(new_routes) > 1:
    raise RuntimeError("Duplicate TrueNAS tunnel routes exist; refusing mutation.")
if old_routes and old_routes[0].get("service") != ORIGIN:
    raise RuntimeError("The legacy TrueNAS tunnel origin has drifted.")
if new_routes and new_routes[0].get("service") != ORIGIN:
    raise RuntimeError("The replacement TrueNAS tunnel origin has drifted.")

zones = api("GET", "/zones?" + urllib.parse.urlencode({"name": ZONE}))
if len(zones) != 1:
    raise RuntimeError("Expected exactly one Midwest24 Cloudflare zone.")
zone_id = zones[0]["id"]
dns_path = f"/zones/{zone_id}/dns_records"
dns = api("GET", dns_path + "?" + urllib.parse.urlencode({"name": NEW_HOST}))
if len(dns) > 1:
    raise RuntimeError("Multiple replacement DNS records exist.")
if dns:
    record = dns[0]
    if record.get("type") != "CNAME" or record.get("content") != TUNNEL_TARGET or not record.get("proxied"):
        raise RuntimeError("The replacement DNS record differs from the governed tunnel record.")

stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
backup = Path(f"/tmp/truenas-admin-hostname-before-{args.phase}-{stamp}.json")
backup.write_text(json.dumps({
    "legacy_application": old,
    "replacement_application": new_matches[0] if new_matches else None,
    "tunnel_configuration": tunnel,
    "replacement_dns": dns[0] if dns else None,
    "workstation_bypass_policy": by_id.get(PC_BYPASS),
}, indent=2, sort_keys=True) + "\n")
backup.chmod(0o600)

current_address_matches = None
if args.phase == "create":
    if not old or not old_routes:
        raise RuntimeError("The legacy application and route are required to create an exact replacement.")
    if not new_matches:
        app = api("POST", f"/accounts/{ACCOUNT}/access/apps", {
            "name": "TrueNAS",
            "type": "self_hosted",
            "domain": NEW_HOST,
            "destinations": [{"type": "public", "uri": NEW_HOST}],
            "session_duration": old.get("session_duration") or "12h",
            "allowed_idps": old.get("allowed_idps") or [],
            "auto_redirect_to_identity": old.get("auto_redirect_to_identity", False),
            "allow_authenticate_via_warp": old.get("allow_authenticate_via_warp", False),
            "app_launcher_visible": old.get("app_launcher_visible", False),
            "policies": [
                {"id": PC_BYPASS, "precedence": 1},
                {"id": ADMIN_ALLOW, "precedence": 2},
            ],
        })
        new_matches = [app]
    if not dns:
        dns = [api("POST", dns_path, {
            "type": "CNAME",
            "name": NEW_HOST,
            "content": TUNNEL_TARGET,
            "proxied": True,
            "ttl": 1,
            "comment": "TrueNAS owner administration through Cloudflare Tunnel",
        })]
    if not new_routes:
        clone = dict(old_routes[0])
        clone["hostname"] = NEW_HOST
        api("PUT", tunnel_path, {"config": {
            **config,
            "ingress": [*ingress[:-1], clone, ingress[-1]],
        }})

elif args.phase == "refresh-bypass":
    route = subprocess.run(
        ["ip", "-4", "route", "show", "default"],
        check=True,
        text=True,
        stdout=subprocess.PIPE,
    ).stdout
    if "default via 192.168.86.1 " not in route:
        raise RuntimeError("mwg-pc is not on the documented home gateway; refusing bypass update.")
    with urllib.request.urlopen("https://api.ipify.org", timeout=30) as response:
        current = ipaddress.ip_address(response.read().decode().strip())
    network = f"{current}/{current.max_prefixlen}"
    policy = by_id[PC_BYPASS]
    api("PUT", f"/accounts/{ACCOUNT}/access/policies/{PC_BYPASS}", {
        "name": policy.get("name"),
        "decision": "bypass",
        "include": [{"ip": {"ip": network}}],
        "exclude": policy.get("exclude") or [],
        "require": policy.get("require") or [],
    })
    current_address_matches = True

elif args.phase == "secure":
    if not args.origin_server_name:
        raise SystemExit("--origin-server-name is required for the secure phase")
    if len(new_routes) != 1:
        raise RuntimeError("Create and test the replacement route before securing it.")
    secured = {
        **new_routes[0],
        "originRequest": {
            **(new_routes[0].get("originRequest") or {}),
            "noTLSVerify": False,
            "originServerName": args.origin_server_name,
        },
    }
    updated = [secured if r.get("hostname") == NEW_HOST else r for r in ingress]
    api("PUT", tunnel_path, {"config": {**config, "ingress": updated}})

elif args.phase == "retire":
    if len(new_matches) != 1 or len(new_routes) != 1 or len(dns) != 1:
        raise RuntimeError("The replacement path is incomplete; refusing retirement.")
    origin_request = new_routes[0].get("originRequest") or {}
    tls_is_verified = origin_request.get("noTLSVerify") is False and bool(origin_request.get("originServerName"))
    tls_exception_is_preserved = bool(old_routes) and origin_request == (old_routes[0].get("originRequest") or {})
    if not tls_is_verified and not (
        args.preserve_origin_tls_exception and tls_exception_is_preserved
    ):
        raise RuntimeError(
            "The replacement route is neither TLS-verified nor an exact, explicitly preserved clone of the legacy exception."
        )
    if old_routes:
        updated = [r for r in ingress if r.get("hostname") != OLD_HOST]
        api("PUT", tunnel_path, {"config": {**config, "ingress": updated}})
    if old:
        api("DELETE", f"/accounts/{ACCOUNT}/access/apps/{OLD_APP}")

# Read back the resources after any mutation.
apps_after = api("GET", f"/accounts/{ACCOUNT}/access/apps?per_page=200")
new_after = [app for app in apps_after if app.get("domain") == NEW_HOST]
old_after = [app for app in apps_after if app.get("domain") == OLD_HOST]
tunnel_after = api("GET", tunnel_path)
routes_after = (tunnel_after.get("config") or {}).get("ingress") or []
new_route_after = [r for r in routes_after if r.get("hostname") == NEW_HOST]
old_route_after = [r for r in routes_after if r.get("hostname") == OLD_HOST]
dns_after = api("GET", dns_path + "?" + urllib.parse.urlencode({"name": NEW_HOST}))

print(json.dumps({
    "phase": args.phase,
    "replacement_application_id": new_after[0].get("id") if len(new_after) == 1 else None,
    "replacement_application_count": len(new_after),
    "replacement_dns_count": len(dns_after),
    "replacement_route": new_route_after,
    "legacy_application_count": len(old_after),
    "legacy_route_count": len(old_route_after),
    "policy_ids": [PC_BYPASS, ADMIN_ALLOW],
    "workstation_bypass_current_address_matches": current_address_matches,
    "backup": str(backup),
    "verification": "PASS",
}, indent=2, sort_keys=True))
